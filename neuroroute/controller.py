"""The loop. The only module that knows the order of things.

estimate → build graph → execute → confidence check → stop, or escalate one tier (max 2) → save trace

`on_event` (optional) receives the progress events described in neuroroute/stream.py, so a UI can animate the
run live. Passing nothing changes no behaviour.
"""
from __future__ import annotations

import time

from neuroroute import config, stream
from neuroroute.brain import confidence, decisions, estimator, executor, graph_builder, planner, policy
from neuroroute.contracts import Attempt, Query, Trace
from neuroroute.providers import bedrock, tools
from neuroroute.storage import trace_store


async def run(query: Query, *, save: bool = True, on_event=None) -> Trace:
    def emit(ev: dict) -> None:
        if on_event:
            on_event(ev)

    trace = Trace(query=query, mode=config.MODE)
    await bedrock.warm()
    t_start = time.perf_counter()

    t0 = time.perf_counter()
    sim = await tools.corpus_similarity(query.text)       # one embedding call; decides retrieval
    route = policy.adjust(estimator.estimate(query, sim))
    trace.estimator_ms = (time.perf_counter() - t0) * 1000
    trace.budget_usd = policy.budget_for(route.flags)
    spent = 0.0
    trace.stop_reason = "max_escalations"

    planned_graph = None
    planning_result = None
    route_sent = False
    for _ in range(config.MAX_ESCALATIONS + 1):
        t_attempt = time.perf_counter()
        if planned_graph is None and planning_result is None and planner.applies(route):
            if not route_sent:   # a planner call may take a while: announce the route first, nodes follow
                emit({"type": "route", "tier": route.tier, "contract": route.contract,
                      "budget": trace.budget_usd, "reason": route.reason})
                route_sent = True
            planned_graph, planning_result = await planner.plan(query, route, trace.budget_usd - spent)
            trace.planning_cost_usd += planning_result.cost_usd
        fallback = planning_result is not None and planned_graph is None
        graph = planned_graph or graph_builder.build(query, route)
        if fallback:
            graph.source = "planner_fallback"
        planned_graph = None

        nmap = stream.node_map(graph, route)
        nodes = list(nmap.values())
        if not route_sent:
            emit({"type": "route", "tier": route.tier, "contract": route.contract,
                  "budget": trace.budget_usd, "reason": route.reason, "nodes": nodes})
            route_sent = True
        else:
            emit({"type": "plan", "nodes": nodes})

        running = [spent]

        def on_step(step, status, result, nmap=nmap, running=running):
            if result is not None:
                running[0] += result.cost_usd
            emit({"type": "step", "id": nmap[step.id], "status": status, "cost": running[0]})

        results = await executor.execute(graph, on_step=on_step if on_event else None)
        if planning_result is not None:
            results.insert(0, planning_result)
            planning_result = None
        answer = next((r.output for r in results if r.step_id == graph.answer_step), "")
        conf = confidence.check(query, route, graph, results, answer)
        emit({"type": "confidence", "passed": conf.passed, "score": conf.score, "reason": conf.reason})

        cost = sum(r.cost_usd for r in results)
        spent += cost
        trace.attempts.append(Attempt(
            route=route, graph=graph, results=results, confidence=conf, answer=answer,
            cost_usd=cost, latency_ms=(time.perf_counter() - t_attempt) * 1000,
            decisions=decisions.describe(route, graph, results, trace.budget_usd),
        ))
        if conf.passed:
            trace.stop_reason = "confident"
            break
        if route.contract == "arithmetic" and any(r.op == "calculator" and r.error for r in results):
            trace.stop_reason = "tool_error"
            break
        nxt = graph_builder.escalate(route)
        if nxt is None:
            trace.stop_reason = "top_tier"     # best effort, flagged as not passed
            break
        if not policy.can_afford(spent, nxt.tier, trace.budget_usd):
            trace.stop_reason = "budget"       # next tier would exceed this query's budget
            break
        emit({"type": "escalate", "tier": nxt.tier, "reason": conf.reason})
        if route.contract == "document" and graph.tier == "B1":
            planned_graph, planning_result = await graph_builder.plan_recovery(query, nxt, conf.reason)
            trace.planning_cost_usd += planning_result.cost_usd
        route = nxt

    last = trace.attempts[-1]
    trace.final_answer = last.answer
    if last.route.contract == "document_math" and not last.confidence.passed:
        trace.final_answer = "Insufficient evidence to calculate the requested change. " + last.confidence.reason
        if trace.stop_reason == "top_tier":
            trace.stop_reason = "insufficient_evidence"
    trace.final_tier = last.graph.tier
    trace.total_cost_usd = sum(a.cost_usd for a in trace.attempts)
    trace.total_latency_ms = (time.perf_counter() - t_start) * 1000

    if save:
        trace_store.save(trace)
    emit({"type": "done", "answer": trace.final_answer, "cost": trace.total_cost_usd,
          "latency_ms": trace.total_latency_ms, "tier": trace.final_tier,
          "stop_reason": trace.stop_reason, "passed": last.confidence.passed})
    return trace
