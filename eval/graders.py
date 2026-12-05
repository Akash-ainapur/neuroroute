"""Automatic grading against gold answers. No LLM judge: every bucket has an exact-ish check."""
from __future__ import annotations

import re

from neuroroute.answers import extract_final, final_letter  # noqa: F401  (one answer reader for prod + eval)

_NUM = re.compile(r"-?\d[\d,]*\.?\d*")
_final = extract_final      # backwards-compatible name


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9 ]", "", s.lower()).strip()


def grade(kind: str, gold: list[str], output: str) -> bool:
    if not output.strip():
        return False
    if kind == "alias":                       # trivia: any alias appears in the final answer
        f = _norm(extract_final(output)) or _norm(output)
        return any(_norm(g) and _norm(g) in f for g in gold)
    if kind == "numeric":
        nums = _NUM.findall(extract_final(output).replace("$", "")) or _NUM.findall(output.replace("$", ""))
        if not nums:
            return False
        try:
            got, want = float(nums[-1].replace(",", "").rstrip(".")), float(gold[0])
        except ValueError:
            return False
        return abs(got - want) <= 0.01 + 1e-9 * abs(want)     # exact up to 2-decimal rounding
    if kind == "letter":
        return final_letter(output) == gold[0].upper()
    if kind == "contains_any":
        t = output.replace(" ", " ")
        return any(g.lower() in t.lower() for g in gold)
    if kind == "contains_all":
        t = output.replace(" ", " ").lower()
        return all(g.lower() in t for g in gold)
    raise ValueError(kind)
