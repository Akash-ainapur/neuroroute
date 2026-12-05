"""Summarise data/results/*.jsonl: accuracy, cost, latency per system and bucket, plus the oracle.

  python eval/report.py [--split test|dev|all]
"""
import argparse
import json
import statistics
from pathlib import Path

RESULTS = Path(__file__).resolve().parent.parent / "data" / "results"
ORDER = ["small", "medium", "large", "rag_large", "cascade", "neuroroute"]
CHEAP_FIRST = ["small", "medium", "large", "rag_large"]      # oracle picks the cheapest correct one


def load(split):
    out = {}
    for f in RESULTS.glob("*.jsonl"):
        rows = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
        out[f.stem] = {r["id"]: r for r in rows if split == "all" or r["split"] == split}
    return out


def add_cascade(res):
    """Simple cascade: small -> medium -> large, escalate only if the answer is empty/errored/a refusal."""
    import re
    refusal = re.compile(r"\b(i can'?t|i cannot|i'm not able|as an ai|i don'?t know|sorry)\b", re.I)
    if not all(k in res for k in ("small", "medium", "large")):
        return
    casc = {}
    for i, s in res["small"].items():
        cost = lat = 0.0
        for name in ("small", "medium", "large"):
            r = res[name].get(i)
            if r is None:
                break
            cost += r["cost"]; lat += r["latency_ms"]
            if name == "large" or not (r["error"] or not r["output"].strip() or refusal.search(r["output"])):
                casc[i] = {**r, "cost": cost, "latency_ms": lat}
                break
    res["cascade"] = casc


def add_oracle(res):
    have = [k for k in CHEAP_FIRST if k in res]
    if not have:
        return
    ids = set.intersection(*(set(res[k]) for k in have))
    orc = {}
    for i in ids:
        candidates = [res[k][i] for k in have if res[k][i]["correct"]]
        pick = min(candidates, key=lambda r: r["cost"]) if candidates else None
        base = pick or res[have[-1]][i]
        orc[i] = {**base, "correct": bool(pick)}
    res["oracle"] = orc


def line(name, rows):
    n = len(rows)
    if not n:
        return ""
    ok = sum(r["correct"] for r in rows)
    cost = sum(r["cost"] for r in rows)
    lat = statistics.mean(r["latency_ms"] for r in rows)
    timing = f"{lat:.0f} ms" if all(r.get("latency_measured_uncached") for r in rows) else "unverified/cache possible"
    errors = sum(bool(r.get("error")) for r in rows)
    cpc = f"${cost / ok:.5f}" if ok else "n/a"
    return f"{name:11} n={n:3}  acc {ok / n:5.1%}  cost ${cost:8.4f}  per-correct {cpc:>10}  errors={errors}  latency {timing}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="all")
    a = ap.parse_args()
    res = load(a.split)
    add_cascade(res); add_oracle(res)
    names = [n for n in ORDER if n in res] + (["oracle"] if "oracle" in res else [])
    print(f"== overall (split={a.split})")
    for n in names:
        print(line(n, list(res[n].values())))
    buckets = sorted({r["bucket"] for rows in res.values() for r in rows.values()})
    print("\n== accuracy by bucket")
    print(f"{'':11} " + "  ".join(f"{b[:11]:>11}" for b in buckets))
    for n in names:
        cells = []
        for b in buckets:
            rows = [r for r in res[n].values() if r["bucket"] == b]
            cells.append(f"{sum(r['correct'] for r in rows) / len(rows):11.0%}" if rows else f"{'-':>11}")
        print(f"{n:11} " + "  ".join(cells))
    if "neuroroute" in res:
        rows = list(res["neuroroute"].values())
        print("\n== neuroroute routing")
        from collections import Counter
        print("first tier:", dict(Counter(r.get("first_tier") for r in rows)),
              " final tier:", dict(Counter(r.get("final_tier") for r in rows)))
        print("stop reasons:", dict(Counter(r.get("stop") for r in rows)),
              " escalated:", sum(1 for r in rows if r.get("escalations")))


if __name__ == "__main__":
    main()
