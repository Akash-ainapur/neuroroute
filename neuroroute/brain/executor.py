"""Executor: runs a Graph. Independent steps run in parallel; $n placeholders are filled from step outputs."""
from __future__ import annotations

import asyncio
import re

from neuroroute.contracts import Graph, Step, StepResult
from neuroroute.providers import bedrock, tools, evidence

_PLACEHOLDER = re.compile(r"\$(\d+)")


def _fill(value, outputs: dict[str, str]):
    if isinstance(value, str):
        return _PLACEHOLDER.sub(lambda m: outputs.get(m.group(1), m.group(0)), value)
    return value


async def _run_step(step: Step, outputs: dict[str, str]) -> StepResult:
    args = {k: _fill(v, outputs) for k, v in step.args.items()}
    if step.op == "llm":
        return await bedrock.call(step.role, args["prompt"], step_id=step.id)
    if step.op == "sample":       # independent draw for self-consistency; never the answer
        return await bedrock.call(step.role, args["prompt"], step_id=step.id, op="sample",
                                  temperature=args["temperature"], sample=args["sample"])
    if step.op == "verify":
        return await bedrock.call(step.role, args["prompt"], step_id=step.id, op="verify",
                                  system="VERIFIER: you check answers against sources. Reply with exactly one word: PASS or FAIL.")
    if step.op == "retrieve":
        return await tools.retrieve(args["query"], step_id=step.id, k=args.get("k", 4))
    if step.op == "calculator":
        return await tools.calculator(args["expression"], step_id=step.id)
    if step.op == "evidence_calc":
        return evidence.calculate(args["extraction"], args["sources"], args["verdict"], step.id)
    if step.op == "render":
        return evidence.render(args["payload"], step.id)
    return StepResult(step.id, step.op, "", error=f"unknown op {step.op}")


async def execute(graph: Graph, on_step=None) -> list[StepResult]:
    """`on_step(step, status, result)` is optional: status is start | done | fail (result is None on start)."""
    if not 1 <= len(graph.steps) <= 6:
        raise ValueError("Graph must contain 1 to 6 nodes")
    seen = set()
    for step in graph.steps:
        if step.id in seen or any(d not in seen for d in step.deps):
            raise ValueError("Duplicate node or invalid/cyclic dependency order")
        if step.op not in {"llm", "sample", "verify", "retrieve", "calculator", "evidence_calc", "render"}:
            raise ValueError("Unsupported graph operation")
        seen.add(step.id)
    if graph.answer_step not in seen:
        raise ValueError("Missing answer node")
    outputs: dict[str, str] = {}
    tasks: dict[str, asyncio.Task] = {}

    async def run(step: Step) -> StepResult:
        if step.deps:
            await asyncio.gather(*(tasks[d] for d in step.deps))
        if on_step:
            on_step(step, "start", None)
        result = await _run_step(step, outputs)
        outputs[step.id] = result.output
        if on_step:
            on_step(step, "fail" if result.error else "done", result)
        return result

    for step in graph.steps:          # steps are listed in dependency order
        tasks[step.id] = asyncio.create_task(run(step))
    return list(await asyncio.gather(*tasks.values()))
