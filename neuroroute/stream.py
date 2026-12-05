"""Turns controller activity into the small event vocabulary the chat UI animates.

Events (all plain dicts, JSON-serialisable):
  route       {tier, contract, budget, reason, nodes?}   first decision; nodes omitted while a planner is still working
  plan        {nodes}                                    the real node list once the graph exists
  step        {id, status: start|done|fail, cost}        cost = running total for the whole query
  confidence  {passed, score, reason}
  escalate    {tier, reason}                             a new attempt is coming; its `plan` follows
  done        {answer, cost, latency_ms, tier, stop_reason, passed}
  error       {message}
"""
from __future__ import annotations

from neuroroute.contracts import Graph, Route, Step


def _kind(step: Step, graph: Graph, route: Route) -> str:
    if step.op == "retrieve":
        return "retrieve"
    if step.op == "verify":
        return "verify"
    if step.op in ("calculator", "evidence_calc"):
        return "calculate"
    if step.op == "render":
        return "render"
    if step.op == "llm":
        if route.contract == "document_math" and step.id == "2":
            return "extract"
        return "answer" if step.id == graph.answer_step else "think"
    return step.op


def node_map(graph: Graph, route: Route) -> dict[str, str]:
    """step id → unique UI node id ('retrieve', 'retrieve:2' for a repeat)."""
    seen: dict[str, int] = {}
    out: dict[str, str] = {}
    for s in graph.steps:
        k = _kind(s, graph, route)
        seen[k] = seen.get(k, 0) + 1
        out[s.id] = k if seen[k] == 1 else f"{k}:{seen[k]}"
    return out
