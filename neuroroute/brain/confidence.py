"""Confidence check: decides pass (stop) or fail (escalate).

Implemented: cheap rule checks (incl. answer admitting missing context) + grounded verifier verdict.
TODO Day 3: self-consistency (2 parallel samples, 3rd on disagreement) for tier A/B,
            grounding check against retrieved text for B1, per-tier thresholds tuned on dev set.
"""
from __future__ import annotations

import re

from neuroroute import config
from neuroroute.answers import agreement, extract_final, final_letter
from neuroroute.contracts import Confidence, Graph, Query, Route, StepResult

_REFUSAL = re.compile(r"\b(i can'?t|i cannot|i'm not able|as an ai|i don'?t know)\b", re.I)
_NO_CONTEXT = re.compile(
    r"(\bstubs?\b|\bplaceholders?\b|no actual data"
    r"|\bno (relevant|real|specific|provided|supplied) (context|information|data|passages?|sources?)"
    r"|(context|sources?|passages?|documents?) (does not|do not|doesn'?t|don'?t|did not|didn'?t) "
    r"(contain|include|provide|mention|have)"
    r"|not (provided|available) in the (context|sources?|passages?)"
    r"|insufficient (context|information)|cannot be determined from)", re.I)
_NUMBER = re.compile(r"-?\d[\d,]*(?:\.\d+)?")


def _answer_value(answer: str) -> str:
    return extract_final(answer) or answer.strip()   # reads LaTeX/markdown-wrapped answers like the grader


def _arithmetic_matches(answer: str, expected: str) -> bool:
    values = _NUMBER.findall(_answer_value(answer))
    if not values:
        return False
    try:
        return abs(float(values[-1].replace(",", "")) - float(expected)) < 1e-6
    except ValueError:
        return False


def check(q: Query, route: Route, graph: Graph, results: list[StepResult], answer: str) -> Confidence:
    samples = [r for r in results if r.op == "sample"]
    checks = {
        # a failed sample is a disagreement (counted below), not a step error that blocks the answer
        "no_step_errors": all(r.error is None for r in results if r.op != "sample"),
        "non_empty": len(answer.strip()) > 0,
        "not_refusal": not _REFUSAL.search(answer),
        "no_missing_context_admission": not _NO_CONTEXT.search(answer),
    }
    verdicts = [r for r in results if r.op == "verify"]
    if verdicts:
        checks["verifier_pass"] = all(r.output.strip().upper().startswith("PASS") for r in verdicts)
    elif route.flags.risk == "high":
        checks["verifier_required_for_high_risk"] = False   # high risk must be verified
    if route.contract == "arithmetic":
        calculations = [r for r in results if r.op == "calculator" and not r.error]
        if calculations:
            checks["matches_calculator"] = _arithmetic_matches(answer, calculations[-1].output)
        else:
            checks["calculator_available"] = False
    if route.contract == "choice":
        options = set(re.findall(r"(?m)^\s*([A-Z])[.)]\s+\S", q.text))
        checks["valid_option"] = final_letter(answer) in options
    if samples:
        votes = agreement(answer, [r.output if not r.error else "" for r in samples], route.contract == "choice")
        checks["self_consistent"] = votes >= config.SC_MIN_AGREE
    if route.contract in {"document", "document_math"}:
        checks["source_present"] = any(r.op == "retrieve" and r.output and "[stub passage" not in r.output
                                       for r in results)
    if route.contract == "document_math":
        checks["evidence_calculation"] = any(r.op == "evidence_calc" and not r.error for r in results)

    if graph.tier in config.FORCE_FAIL_TIERS:
        checks["forced_fail(test)"] = False

    score = sum(checks.values()) / len(checks)
    failed = [k for k, ok in checks.items() if not ok]
    return Confidence(passed=not failed, score=round(score, 2), checks=checks,
                      reason="all checks passed" if not failed else "failed: " + ", ".join(failed))
