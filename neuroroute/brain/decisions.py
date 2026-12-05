"""The five per-query decisions from the brief, made visible. Pure description, no logic of its own."""
from __future__ import annotations

from neuroroute.contracts import Graph, Route, StepResult


def describe(route: Route, graph: Graph, results: list[StepResult], budget_usd: float) -> dict:
    ops = {s.op for s in graph.steps}
    models = sorted({(r.model or "").split(":")[0] for r in results if r.op in ("llm", "sample", "verify") and r.model})
    modality = route.flags.modality
    return {
        "proof_contract": route.contract,
        "which_models": models,
        "retrieval": "retrieve" in ops,
        "vision_audio": {"needed": modality != "text", "modality": modality,
                         "handled": modality == "text"},       # image/audio path not built yet
        "tool": "calculator" if "calculator" in ops else "evidence_calculator" if "evidence_calc" in ops else None,
        "verifier": "verify" in ops,
        "budget_usd": budget_usd,
        "spent_usd": round(sum(r.cost_usd for r in results), 6),
        "pathway_source": graph.source,
    }
