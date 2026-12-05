"""Run systems over data/bench.jsonl, grade automatically, append results to data/results/<system>.jsonl.

  python eval/run_bench.py --systems small medium large rag_large          # baselines (concurrent)
  python eval/run_bench.py --systems neuroroute --conc 1                   # sequential: honest latency
Resumable: ids already in the results file are skipped.
"""
import argparse
import asyncio
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("NEUROROUTE_MODE", "live")

from eval.graders import grade  # noqa: E402
from neuroroute import controller  # noqa: E402
from neuroroute.contracts import Query  # noqa: E402
from neuroroute.providers import bedrock, tools  # noqa: E402

RESULTS = ROOT / "data" / "results"


async def direct(role):
    async def fn(q):
        r = await bedrock.call(role, q["query"], step_id="1")
        return {"output": r.output, "cost": r.cost_usd, "latency_ms": r.latency_ms, "error": r.error}
    return fn


async def rag_large(q):
    ret = await tools.retrieve(q["query"], step_id="1")
    r = await bedrock.call("large", f"Use only this context:\n{ret.output}\n\nQuestion: {q['query']}", step_id="2")
    return {"output": r.output, "cost": ret.cost_usd + r.cost_usd, "latency_ms": ret.latency_ms + r.latency_ms,
            "error": r.error or ret.error}


async def neuroroute(q):
    t = await controller.run(Query(q["query"]), save=False)
    return {"output": t.final_answer, "cost": t.total_cost_usd, "latency_ms": t.total_latency_ms, "error": None,
            "first_tier": t.attempts[0].graph.tier, "final_tier": t.final_tier,
            "escalations": len(t.attempts) - 1, "stop": t.stop_reason, "passed": t.attempts[-1].confidence.passed}


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--systems", nargs="+", required=True)
    ap.add_argument("--conc", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--split", choices=["all", "dev", "test"], default="all")
    ap.add_argument("--tag", default="")
    ap.add_argument("--no-cache", action="store_true", help="Make fresh model calls for latency measurement")
    a = ap.parse_args()
    if a.no_cache:
        os.environ["NEUROROUTE_NO_CACHE"] = "1"
    queries = [json.loads(l) for l in (ROOT / "data" / "bench.jsonl").read_text(encoding="utf-8").splitlines()]
    if a.split != "all":
        queries = [q for q in queries if q["split"] == a.split]
    if a.limit:
        queries = queries[:a.limit]
    await bedrock.warm()
    RESULTS.mkdir(parents=True, exist_ok=True)
    for name in a.systems:
        fn = {"small": await direct("small"), "medium": await direct("medium"), "large": await direct("large"),
              "rag_large": rag_large, "neuroroute": neuroroute}[name]
        path = RESULTS / f"{name}{'_' + a.tag if a.tag else ''}.jsonl"
        prev = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []
        prev = [r for r in prev if not r.get("error")]          # errored rows are re-run
        path.write_text("".join(json.dumps(r) + "\n" for r in prev), encoding="utf-8")
        done = {r["id"] for r in prev}
        todo = [q for q in queries if q["id"] not in done]
        sem = asyncio.Semaphore(a.conc)

        async def one(q):
            async with sem:
                started = time.perf_counter()
                try:
                    res = await fn(q)
                except Exception as e:
                    res = {"output": "", "cost": 0.0, "latency_ms": 0.0, "error": f"{type(e).__name__}: {e}"}
                res.update(id=q["id"], bucket=q["bucket"], split=q["split"],
                           correct=grade(q["grader"], q["gold"], res["output"]))
                res["wall_latency_ms"] = (time.perf_counter() - started) * 1000
                res["latency_measured_uncached"] = a.no_cache
                if a.no_cache:
                    res["latency_ms"] = res["wall_latency_ms"]
                with open(path, "a", encoding="utf-8") as f:
                    f.write(json.dumps(res) + "\n")
                return res

        res = await asyncio.gather(*(one(q) for q in todo))
        ok = sum(r["correct"] for r in res)
        print(f"{name:11} ran {len(res):3}  correct {ok:3}  cost ${sum(r['cost'] for r in res):.4f}", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
