"""Complexity estimator: query → Route (tier + flags).

Stage 0 (rules, <1 ms)        — implemented below.
Stage 1 (local classifier)    — TODO Day 2: embeddings + kNN/logreg trained on labeled train pool.
Stage 2 (Nova Micro flags)    — TODO Day 2: only when Stage 1 is unsure.
"""
from __future__ import annotations

import re

from neuroroute.contracts import Flags, Query, Route

_MATH = re.compile(r"\d+(\.\d+)?\s*[-+*/^%x×]\s*\d")
_FIN = r"(revenues?|operating (income|margin)|net income|EPS|backlog)"
_RETRIEVAL = re.compile(
    r"\b(latest|today|current|recent|according to|earnings|report|filing|cite)\b"
    r"|\b(the|this|attached|given|provided) (document|source)s?\b"
    r"|\bQ[1-4]\s*(FY)?\s*(20)?\d\d\b|\b(quarterly|fiscal|10-?[KQ]|8-?K)\b"
    rf"|\b{_FIN}\b.*\b(Alphabet|Google)\b|\b(Alphabet|Google)\b.*\b{_FIN}\b", re.I)
_HARD = re.compile(r"\b(compare|analy[sz]e|predict|evaluate|trade-?offs?|step by step|why does|implications?)\b", re.I)
_RISK = re.compile(r"\b(dose|dosage|medication|diagnos\w*|symptom\w*|legal|lawsuit|contract|invest\w*|tax|surgery|overdose)\b", re.I)
_CHOICE = re.compile(r"(?m)^\s*[A-D][.)]\s+\S")
_WORD_PROBLEM = re.compile(r"\b(how many|how much|how long|how far|total|calculate|number of|amount of)\b", re.I)


def _stage0_rules(q: Query, corpus_sim: float | None = None) -> Route:
    text = q.text
    f = Flags()
    reasons = []
    from neuroroute import config

    if any(p.lower().endswith((".png", ".jpg", ".jpeg", ".webp")) for p in q.attachments):
        f.modality = "image"; reasons.append("image attachment")
    elif any(p.lower().endswith((".wav", ".mp3", ".m4a")) for p in q.attachments):
        f.modality = "audio"; reasons.append("audio attachment")

    if _RISK.search(text):
        f.risk = "high"; reasons.append("risk keyword")
    if corpus_sim is not None:              # measured: does the query match the indexed documents?
        f.needs_retrieval = corpus_sim >= config.RETRIEVAL_MIN_SIM
        reasons.append(f"{'matches' if f.needs_retrieval else 'no match in'} indexed documents ({corpus_sim:.2f})")
    elif _RETRIEVAL.search(text):           # fallback when similarity can't be measured (mock mode / no index)
        f.needs_retrieval = True; reasons.append("needs sources")
    if _MATH.search(text):
        f.needs_tool = True; reasons.append("arithmetic")
    choice = len(_CHOICE.findall(text)) >= 3
    word_problem = len(re.findall(r"\d+", text)) >= 2 and bool(_WORD_PROBLEM.search(text)) and not f.needs_retrieval
    if choice:
        reasons.append("multiple choice")
    if _HARD.search(text) or (len(text) > 300 and not choice and not word_problem):
        f.difficulty = "hard"; reasons.append("multi-step / long")
    elif f.needs_retrieval or len(text) > 120:
        f.difficulty = "medium"

    # Flags → tier. Order matters: the most demanding signal wins.
    if choice or f.difficulty == "hard" or f.risk == "high":
        tier = "C"
    elif f.needs_retrieval:
        tier = "B1"
    elif f.needs_tool:
        tier = "B2"
    else:
        tier = "A"
    contract = ("document" if f.needs_retrieval else "choice" if choice else
                "arithmetic" if f.needs_tool else "multistep" if f.difficulty == "hard" else "general")
    if f.needs_retrieval and re.search(r"percentage change|percent change|growth rate|change in|by how much|difference (between|in|of)|calculate", text, re.I):
        contract, tier = "document_math", "B1"
    return Route(tier=tier, flags=f, source="rules", reason=", ".join(reasons) or "no signals → cheapest tier",
                 contract=contract)


def estimate(q: Query, corpus_sim: float | None = None) -> Route:
    route = _stage0_rules(q, corpus_sim)
    # TODO Day 2: if rules found no strong signal, ask Stage 1 classifier; if its margin is low, Stage 2 LLM.
    return route
