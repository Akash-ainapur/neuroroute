"""Non-LLM tools: retrieval over the local Titan index (numpy cosine; falls back to keyword overlap) and a calculator."""
from __future__ import annotations

import ast
import asyncio
import json
import operator
import re
import time

import numpy as np

from neuroroute import config
from neuroroute.contracts import StepResult
from neuroroute.providers import bedrock


_index = None


def _load_index():
    global _index
    if _index is None:
        cf, vf = config.INDEX_DIR / "chunks.json", config.INDEX_DIR / "vectors.npy"
        if cf.exists() and vf.exists():
            _index = (json.loads(cf.read_text(encoding="utf-8")), np.load(vf))
        else:
            _index = ([], None)
    return _index


_WORD = re.compile(r"[a-z0-9$%.]{3,}")


def _keyword_rank(query: str, chunks: list[dict], k: int) -> list[int]:
    q = set(_WORD.findall(query.lower()))
    scores = [len(q & set(_WORD.findall(c["text"].lower()))) / (1 + len(c["text"]) / 2000) for c in chunks]
    return sorted(range(len(chunks)), key=lambda i: -scores[i])[:k]


async def corpus_similarity(query: str) -> float | None:
    """Highest cosine similarity between the query and any indexed chunk; None when it can't be measured
    (mock mode, no index, or the embedding call failed), in which case the estimator keeps its keyword rules."""
    chunks, vecs = _load_index()
    if config.MODE != "live" or vecs is None or not chunks:
        return None
    try:
        q = np.array(await bedrock.embed(query), dtype="float32")
    except Exception:
        return None
    return float((vecs @ q).max())


async def retrieve(query: str, *, step_id: str = "", k: int = config.TOP_K) -> StepResult:
    """Top-k passages from the local index. Titan embeddings in live mode; keyword overlap in mock mode."""
    t0 = time.perf_counter()
    chunks, vecs = _load_index()
    if not chunks:
        await asyncio.sleep(config.MOCK_LATENCY_S["retrieve"])
        passages = [f"[stub passage {i + 1} for: {query[:60]}]" for i in range(k)]
        return StepResult(step_id, "retrieve", "\n".join(passages), latency_ms=(time.perf_counter() - t0) * 1000)

    cost, model, tokens, error = 0.0, "keyword", 0, None
    try:
        if config.MODE == "live" and vecs is not None:
            q = np.array(await bedrock.embed(query), dtype="float32")
            top = [int(i) for i in np.argsort(-(vecs @ q))[:k]]
            model, tokens = config.EMBED_MODEL, len(query) // 4
            cost = tokens / 1e6 * config.EMBED_PRICE_PER_M
        else:
            await asyncio.sleep(config.MOCK_LATENCY_S["retrieve"])
            top = _keyword_rank(query, chunks, k)
        out = "\n\n".join(f"[{chunks[i]['doc']} #{chunks[i]['n']}] {chunks[i]['text']}" for i in top)
    except Exception as e:
        out, error = "", f"retrieve: {e}"
    return StepResult(step_id, "retrieve", out, model=model, input_tokens=tokens, cost_usd=cost,
                      latency_ms=(time.perf_counter() - t0) * 1000, error=error)


_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.Pow: operator.pow, ast.USub: operator.neg, ast.Mod: operator.mod}


def _eval(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.left), _eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.operand))
    raise ValueError("unsupported expression")


async def calculator(expression: str, *, step_id: str = "") -> StepResult:
    """Safe arithmetic only (no eval)."""
    t0 = time.perf_counter()
    try:
        out, err = str(_eval(ast.parse(expression, mode="eval").body)), None
    except Exception as e:
        out, err = "", f"calculator: {e}"
    return StepResult(step_id, "calculator", out, latency_ms=(time.perf_counter() - t0) * 1000, error=err)
