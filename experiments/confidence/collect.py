"""Collect confidence signals for the cached Nova Micro answers on the DEV split.

  python experiments/confidence/collect.py

Makes only new calls: Nova Micro verifier, Nova Lite verifier, 3 Nova Micro samples at T=0.7.
Gold answers are never read here. Writes out/signals_dev.jsonl. Has its own cache under out/cache/.
Production code is imported read-only (prices, AWS client); nothing in neuroroute/ or data/ is written.
"""
import asyncio
import hashlib
import json
import sys
import random
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))

from neuroroute import config  # noqa: E402
from neuroroute.providers import bedrock  # noqa: E402  (only its AWS client factory is used)

# dev by default. "test" only for the single, pre-registered confirmation run: python collect.py test
SPLIT = sys.argv[1] if len(sys.argv) > 1 else "dev"
assert SPLIT in ("dev", "test")
OUT = HERE / "out"
CACHE = OUT / "cache"
MICRO, LITE = config.MODELS["small"], config.MODELS["medium"]
N_SAMPLES, SAMPLE_TEMP = 3, 0.7
SEM = asyncio.Semaphore(2)


def verifier_prompt(question: str, answer: str) -> str:
    """Built from the question and the proposed answer only: no gold, no other system's output."""
    return (f"Question: {question}\n\nProposed answer: {answer}\n\n"
            "Is the proposed answer correct? Reply with exactly one word: PASS or FAIL.")


def _converse(model_id, prompt, temperature, max_tokens):
    for attempt in range(14):
        try:
            r = bedrock._get_client().converse(
                modelId=model_id, messages=[{"role": "user", "content": [{"text": prompt}]}],
                inferenceConfig={"maxTokens": max_tokens, "temperature": temperature})
            text = "".join(b.get("text", "") for b in r["output"]["message"]["content"])
            u = r.get("usage", {})
            return text, u.get("inputTokens", 0), u.get("outputTokens", 0)
        except Exception as e:
            if "ExpiredToken" in str(e) and attempt < 13:
                bedrock._reset_client(); continue
            if "Throttl" in str(e) and attempt < 13:
                time.sleep(min(30, 2 ** attempt) + random.random()); continue
            raise


async def call(model_id, prompt, *, temperature=0.0, max_tokens=1024, sample=0):
    """Experiment-local cache keyed by (model, prompt, temperature, max_tokens, sample index)."""
    key = hashlib.sha256(json.dumps([model_id, prompt, temperature, max_tokens, sample]).encode()).hexdigest()
    f = CACHE / f"{key}.json"
    if f.exists():
        c = json.loads(f.read_text(encoding="utf-8"))
    else:
        async with SEM:
            text, i, o = await asyncio.to_thread(_converse, model_id, prompt, temperature, max_tokens)
        c = {"text": text, "in": i, "out": o}
        f.write_text(json.dumps(c), encoding="utf-8")
    p_in, p_out = config.PRICES[model_id]
    return {"text": c["text"], "cost": (c["in"] * p_in + c["out"] * p_out) / 1e6}


async def one(q, answer):
    vp = verifier_prompt(q["query"], answer)
    micro, lite, *samples = await asyncio.gather(
        call(MICRO, vp, max_tokens=5), call(LITE, vp, max_tokens=5),
        *(call(MICRO, q["query"], temperature=SAMPLE_TEMP, sample=s + 1) for s in range(N_SAMPLES)))
    return {"id": q["id"], "verifier_micro": micro["text"], "verifier_micro_cost": micro["cost"],
            "verifier_lite": lite["text"], "verifier_lite_cost": lite["cost"],
            "samples": [s["text"] for s in samples], "samples_cost": sum(s["cost"] for s in samples)}


async def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    bench = [json.loads(l) for l in (ROOT / "data" / "bench.jsonl").read_text(encoding="utf-8").splitlines()]
    # Strip gold before anything else sees the questions.
    questions = [{"id": q["id"], "query": q["query"]} for q in bench if q["split"] == SPLIT]
    small = {r["id"]: r for r in map(json.loads, (ROOT / "data/results/small.jsonl").read_text(encoding="utf-8").splitlines())}
    assert all(small[q["id"]]["split"] == SPLIT for q in questions)
    await asyncio.to_thread(bedrock._get_client)
    rows = await asyncio.gather(*(one(q, small[q["id"]]["output"]) for q in questions))
    (OUT / f"signals_{SPLIT}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    print(f"{len(rows)} queries  micro ${sum(r['verifier_micro_cost'] for r in rows):.5f}  "
          f"lite ${sum(r['verifier_lite_cost'] for r in rows):.5f}  samples ${sum(r['samples_cost'] for r in rows):.5f}")


if __name__ == "__main__":
    asyncio.run(main())
