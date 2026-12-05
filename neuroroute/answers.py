"""Reading a model's final answer, and comparing two answers. Shared by the confidence check and the graders,
so production and evaluation read answers the same way. No gold answers are involved here.

Self-consistency logic is copied unchanged from experiments/confidence/analyze.py (dev/test-validated there).
"""
from __future__ import annotations

import re

_LATEX_WRAP = re.compile(r"\\(?:boxed|text|textbf|mathrm|mathbf)\s*\{([^{}]*)\}")
_LATEX_NOISE = re.compile(r"\\[\(\)\[\]]|\$|\*\*|\\,")
_NUM = re.compile(r"-?\d[\d,]*(?:\.\d+)?")


def _unlatex(s: str) -> str:
    for _ in range(3):                                  # nested \boxed{\text{H}}
        s = _LATEX_WRAP.sub(r"\1", s)
    return _LATEX_NOISE.sub(" ", s).strip()


def extract_final(text: str) -> str:
    """The model's final answer: last 'Answer:' line, else last \\boxed{...}, else last line with content."""
    m = re.findall(r"answer\s*(?:is)?\s*[:\-]\s*(.+)", text, re.I)
    if m and _unlatex(m[-1]).strip(" .*"):
        return _unlatex(m[-1])
    boxed = re.findall(r"\\boxed\s*\{((?:[^{}]|\{[^{}]*\})*)\}", text)
    if boxed:
        return _unlatex(boxed[-1])
    lines = [l for l in (_unlatex(x) for x in text.strip().splitlines()) if re.search(r"[A-Za-z0-9]", l)]
    return lines[-1] if lines else ""


def final_letter(text: str) -> str | None:
    """Choice letter A-J from the final answer, tolerant of LaTeX/markdown wrappers; None if ambiguous."""
    f = extract_final(text).strip(" *().:")
    m = re.match(r"\(?([A-J])(?:[\s.):,]|$)", f)
    if m:
        return m.group(1)
    letters = set(re.findall(r"(?<![A-Za-z])([A-J])(?![A-Za-z])", f))
    return letters.pop() if len(letters) == 1 else None


def normalise(text: str, choice: bool) -> tuple[str, object]:
    """Final answer → (kind, comparable value). value is None when nothing could be read."""
    f = extract_final(text) if text.strip() else ""
    if choice:
        return "letter", final_letter(text)
    nums = _NUM.findall(f.replace("$", ""))
    if nums:
        try:
            return "number", round(float(nums[-1].replace(",", "")), 6)
        except ValueError:
            pass
    return "text", re.sub(r"[^a-z0-9 ]", "", f.lower()).strip() or None


def agrees(a: tuple, b: tuple) -> bool:
    """Unreadable answers never agree (a blocked or unparseable sample counts as disagreement)."""
    if a[1] is None or b[1] is None or a[0] != b[0]:
        return False
    if a[0] == "text":
        return a[1] == b[1] or (len(min(a[1], b[1], key=len)) >= 3 and (a[1] in b[1] or b[1] in a[1]))
    return a[1] == b[1]


def agreement(answer: str, samples: list[str], choice: bool) -> int:
    """How many samples give the same final answer as `answer`."""
    orig = normalise(answer, choice)
    return sum(agrees(orig, normalise(s, choice)) for s in samples)
