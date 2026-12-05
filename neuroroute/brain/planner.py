"""Bounded graph planner.

A medium model proposes a small execution graph as JSON; `validate` compiles it into the executor's Graph
only if it passes every structural, safety and spending rule. Anything else is rejected, and the controller
falls back to the fixed template. The model never executes anything and never adds an operation.
"""
from __future__ import annotations

import json
import re
from dataclasses import replace

from neuroroute import config
from neuroroute.contracts import Graph, Query, Route, Step, StepResult
from neuroroute.providers import bedrock

OPS = {"retrieve", "llm", "verify", "calculator"}
ROLES = {"small", "medium", "large"}
MAX_NODES = 6
PLANNED_CONTRACTS = {"multistep", "document"}
_REF = re.compile(r"\$(\d+)")
_EXPR = re.compile(r"[\d\.\s\(\)\+\-\*/%\$]+")

# Pre-flight cost estimate per node (USD), used only to refuse plans that cannot fit the query's budget.
EST_NODE_COST = {("retrieve", None): 0.000002, ("calculator", None): 0.0,
                 ("llm", "small"): 0.0001, ("llm", "medium"): 0.0004, ("llm", "large"): 0.012,
                 ("verify", "small"): 0.0002, ("verify", "medium"): 0.0006}


class PlanError(ValueError):
    pass


_PROMPT = (
    "You design a small execution graph that answers the user's question. Reply with one JSON object only.\n"
    'Schema: {"nodes":[{"id":"1","op":"retrieve","query":"...","k":4,"deps":[]},'
    '{"id":"2","op":"llm","role":"small","prompt":"... $1 ...","deps":["1"]},'
    '{"id":"3","op":"calculator","expression":"$2","deps":["2"]},'
    '{"id":"4","op":"verify","role":"small","prompt":"...","deps":["1","2"]}],"answer":"2"}\n'
    "Operations: retrieve (search the document index, k is 2, 4 or 8), llm (role small, medium or large), "
    "calculator (arithmetic only; the expression may be $n of an llm node that outputs just an expression), "
    "verify (an llm that replies PASS or FAIL about an earlier answer; role small or medium).\n"
    "Rules: at most 6 nodes. Ids are single digits in ascending order. A node may use $n in its text only if n is "
    "listed in its deps, and deps must point to earlier ids. Independent retrievals or drafts must not depend on "
    "each other, so they run in parallel. Every node except the answer must be used by a later node. "
    "$Q stands for the user's question text and may be used in prompts and retrieve queries. "
    "The answer node is the llm or calculator node whose output is shown to the user, never a retrieve or verify node. Use at most one large model, only for the final answer; "
    "use small models for sub-tasks. If the question needs sources, include a retrieve node and make the answer "
    "depend on it. If it needs no documents, do not retrieve. Add a verify node when the question is risky.\n"
    'Example A (two separate facts then synthesis): {"nodes":[{"id":"1","op":"retrieve","query":"widget sales region north","k":4,"deps":[]},'
    '{"id":"2","op":"retrieve","query":"widget sales region south","k":4,"deps":[]},'
    '{"id":"3","op":"llm","role":"large","prompt":"North sources:\\n$1\\nSouth sources:\\n$2\\nAnswer using only these: $Q","deps":["1","2"]},'
    '{"id":"4","op":"verify","role":"small","prompt":"Sources:\\n$1\\n$2\\nAnswer:\\n$3\\nPASS only if every claim is supported.","deps":["1","2","3"]}],"answer":"3"}\n'
    'Example B (pure reasoning): {"nodes":[{"id":"1","op":"llm","role":"small","prompt":"List the key considerations for: $Q","deps":[]},'
    '{"id":"2","op":"llm","role":"large","prompt":"Considerations:\\n$1\\nNow answer carefully: $Q","deps":["1"]}],"answer":"2"}\n'
)


def applies(route: Route) -> bool:
    return route.tier == "C" and route.contract in PLANNED_CONTRACTS


def _json_object(text: str) -> dict:
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise PlanError("planner returned no JSON object")
    try:
        obj = json.loads(m.group())
    except json.JSONDecodeError as e:
        raise PlanError(f"planner JSON did not parse: {e.msg}")
    if not isinstance(obj, dict):
        raise PlanError("planner JSON is not an object")
    return obj


def validate(obj: dict, q: Query, route: Route, budget: float) -> Graph:
    """Compile a proposed plan into a Graph, or raise PlanError with the first violated rule."""
    nodes, answer = obj.get("nodes"), str(obj.get("answer", ""))
    if not isinstance(nodes, list) or not 1 <= len(nodes) <= MAX_NODES:
        raise PlanError(f"plan must have 1 to {MAX_NODES} nodes")
    steps, ids, deps_of, used = [], [], {}, set()
    larges, est = 0, 0.0
    for n in nodes:
        if not isinstance(n, dict):
            raise PlanError("node is not an object")
        nid, op = str(n.get("id", "")), n.get("op")
        if not re.fullmatch(r"[1-9]", nid) or nid in ids:
            raise PlanError(f"bad or duplicate node id {nid!r}")
        if op not in OPS:
            raise PlanError(f"operation {op!r} is not allowed")
        raw_deps = n.get("deps", [])
        if not isinstance(raw_deps, list):
            raise PlanError(f"node {nid} deps must be a list")
        deps = [str(d) for d in raw_deps]
        if any(d not in ids for d in deps):
            raise PlanError(f"node {nid} depends on a later or unknown node")
        role = None
        if op == "retrieve":
            k = n.get("k", 4)
            if k not in (2, 4, 8):
                raise PlanError(f"node {nid}: k must be 2, 4 or 8")
            args = {"query": str(n.get("query") or "$Q")[:400], "k": k}
        elif op in ("llm", "verify"):
            role = n.get("role")
            if role not in ROLES or (op == "verify" and role == "large"):
                raise PlanError(f"node {nid}: role {role!r} is not allowed for {op}")
            prompt = str(n.get("prompt", ""))
            if not prompt.strip() or len(prompt) > 4000:
                raise PlanError(f"node {nid}: prompt is empty or too long")
            args = {"prompt": prompt}
            larges += role == "large" and op == "llm"
        else:
            expr = str(n.get("expression", ""))
            if not expr.strip() or not _EXPR.fullmatch(expr):
                raise PlanError(f"node {nid}: calculator expression must be arithmetic or $n")
            args = {"expression": expr}
        for text in args.values():
            for ref in _REF.findall(text) if isinstance(text, str) else []:
                if ref not in deps:
                    raise PlanError(f"node {nid} uses ${ref} without listing it in deps")
        args = {key: (v.replace("$Q", q.text) if isinstance(v, str) else v) for key, v in args.items()}
        est += EST_NODE_COST[(op, role)]
        steps.append(Step(nid, op, role, args, deps))
        ids.append(nid)
        deps_of[nid] = deps
        used.update(deps)

    if answer not in ids:
        raise PlanError("answer node does not exist")
    if next(s.op for s in steps if s.id == answer) not in ("llm", "calculator"):
        raise PlanError("answer node must be an llm or calculator node")
    if larges > 1:
        raise PlanError("at most one large model node is allowed")
    verifier_ids = {s.id for s in steps if s.op == "verify"}     # consumed by the confidence check, not by a node
    dead = [i for i in ids if i != answer and i not in used and i not in verifier_ids]
    if dead:
        raise PlanError(f"node {dead[0]} is never used")

    def ancestors(nid: str) -> set[str]:
        out, stack = set(), list(deps_of[nid])
        while stack:
            d = stack.pop()
            if d not in out:
                out.add(d)
                stack.extend(deps_of[d])
        return out

    anc = ancestors(answer)
    ops = {s.id: s.op for s in steps}
    if route.flags.needs_retrieval and not any(ops[a] == "retrieve" for a in anc):
        raise PlanError("the question needs sources but the answer does not depend on a retrieve node")
    if route.flags.risk == "high" and not any(s.op == "verify" and answer in s.deps for s in steps):
        raise PlanError("a high-risk question needs a verify node on the answer")
    if est > budget:
        raise PlanError(f"estimated cost ${est:.4f} exceeds the remaining budget ${max(budget, 0):.4f}")
    return Graph(route.tier, steps, answer_step=answer, source="planner")


async def plan(q: Query, route: Route, budget: float) -> tuple[Graph | None, StepResult]:
    """Ask the planner for a graph; if the validator rejects it, show the model the reason and ask once more.
    Returns (graph, plan step result with the summed cost); graph is None when both plans are rejected."""
    base = (_PROMPT + f"Needs sources: {route.flags.needs_retrieval}. Risk: {route.flags.risk}. "
            f"Budget left: ${budget:.4f}.\nQuestion: {q.text}\n")
    prompt, cost, latency, notes, last = base + "JSON:", 0.0, 0.0, [], None
    for attempt in range(2):
        res = await bedrock.call("medium", prompt, step_id="plan", op="plan", max_tokens=900)
        cost, latency, last = cost + res.cost_usd, latency + res.latency_ms, res
        if res.error:
            notes.append(f"planner unavailable: {res.error[:100]}")
            break
        try:
            graph = validate(_json_object(res.output), q, route, budget)
        except PlanError as e:
            notes.append(f"attempt {attempt + 1} rejected: {e}")
            prompt = base + f"Your previous plan was rejected: {e}. Fix exactly that and reply with JSON only.\nJSON:"
            continue
        summary = " | ".join(f"{s.id}:{s.op}{'(' + s.role + ')' if s.role else ''}<-{','.join(s.deps) or '-'}"
                             for s in graph.steps)
        notes.append(f"plan accepted: {summary}; answer={graph.answer_step}")
        return graph, replace(last, output="; ".join(notes), cost_usd=cost, latency_ms=latency, error=None)
    return None, replace(last, output="; ".join(notes) + "; template used", cost_usd=cost,
                         latency_ms=latency, error=None)
