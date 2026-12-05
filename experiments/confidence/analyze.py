"""Score the confidence strategies against gold answers (DEV only). No API calls.

  python experiments/confidence/analyze.py

Reads out/signals_dev.jsonl + data/results/{small,large,rag_large}.jsonl + gold from data/bench.jsonl.
Writes out/per_query.csv and out/summary.md. Gold is used here for scoring only.
"""
import csv
import json
import re
import sys
from dataclasses import replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))

from eval.graders import extract_final as _final, final_letter  # noqa: E402  (same extractor the grader uses)
from neuroroute.brain import confidence, estimator  # noqa: E402
from neuroroute.contracts import Graph, Query, Step, StepResult  # noqa: E402

OUT = HERE / "out"
SPLIT = sys.argv[1] if len(sys.argv) > 1 else "dev"
assert SPLIT in ("dev", "test")
_NUM = re.compile(r"-?\d[\d,]*(?:\.\d+)?")


def jsonl(p):
    return {r["id"]: r for r in map(json.loads, Path(p).read_text(encoding="utf-8").splitlines()) if r}


# ---------- strategies: each returns accept (True/False) without seeing gold ----------
def s1_rules(question, answer):
    """Production confidence.check, unchanged, on a one-node graph. Tool contracts (document/arithmetic)
    are treated as general because their checks look for retrieve/calculator steps this answer never had."""
    route = estimator.estimate(Query(question))
    if route.contract in {"document", "document_math", "arithmetic"}:
        route = replace(route, contract="general")
    graph = Graph("A", [Step("1", "llm", "small", {"prompt": question})], answer_step="1")
    c = confidence.check(Query(question), route, graph, [StepResult("1", "llm", answer)], answer)
    return c.passed, c.reason


def verdict(text):
    return text.strip().upper().startswith("PASS"), not re.match(r"\s*(PASS|FAIL)", text, re.I)


def normalise(text, choice):
    """Final answer → comparable key. Returns (kind, value)."""
    f = _final(text) if text.strip() else ""
    if choice:
        return "letter", final_letter(text)
    nums = _NUM.findall(f.replace("$", ""))
    if nums:
        try:
            return "number", round(float(nums[-1].replace(",", "")), 6)
        except ValueError:
            pass
    return "text", re.sub(r"[^a-z0-9 ]", "", f.lower()).strip() or None


def agrees(a, b):
    if a[1] is None or b[1] is None or a[0] != b[0]:
        return False
    if a[0] == "text":
        return a[1] == b[1] or (len(min(a[1], b[1], key=len)) >= 3 and (a[1] in b[1] or b[1] in a[1]))
    return a[1] == b[1]


def s4_votes(question, answer, samples):
    choice = estimator.estimate(Query(question)).contract == "choice"
    orig = normalise(answer, choice)
    return sum(agrees(orig, normalise(s, choice)) for s in samples), orig[0]


# ---------- scoring ----------
def score(rows, accept_key, ver_cost_key=None, doc_target="large"):
    n = len(rows)
    caught = sum(1 for r in rows if not r[accept_key] and not r["micro_ok"])
    wrong_acc = sum(1 for r in rows if r[accept_key] and not r["micro_ok"])
    right_rej = sum(1 for r in rows if not r[accept_key] and r["micro_ok"])
    ver = sum(r[ver_cost_key] for r in rows) if ver_cost_key else 0.0
    correct = esc_cost = 0.0
    for r in rows:
        if r[accept_key]:
            correct += r["micro_ok"]
        else:
            tgt = "rag" if doc_target == "rag" and r["bucket"] == "doc_qa" else "large"
            correct += r[f"{tgt}_ok"]; esc_cost += r[f"{tgt}_cost"]
    total = sum(r["micro_cost"] for r in rows) + ver + esc_cost
    return {"n": n, "caught": caught, "wrong_accepted": wrong_acc, "right_rejected": right_rej,
            "escalated": caught + right_rej, "ver_cost": ver, "esc_cost": esc_cost,
            "acc": correct / n, "total_cost": total}


def main():
    bench, sig = jsonl(ROOT / "data/bench.jsonl"), jsonl(OUT / f"signals_{SPLIT}.jsonl")
    small, large, rag = (jsonl(ROOT / f"data/results/{s}.jsonl") for s in ("small", "large", "rag_large"))
    rows = []
    for i, s in sig.items():
        if i not in bench:          # removed from the benchmark (see eval/GOLD_FIXES.md)
            continue
        q, m = bench[i], small[i]
        assert q["split"] == SPLIT
        s1, s1_reason = s1_rules(q["query"], m["output"])
        v_micro, micro_odd = verdict(s["verifier_micro"])
        v_lite, lite_odd = verdict(s["verifier_lite"])
        votes, kind = s4_votes(q["query"], m["output"], s["samples"])
        rows.append({
            "id": i, "bucket": q["bucket"], "question": q["query"][:160].replace("\n", " "),
            "gold": " | ".join(q["gold"][:2]), "micro_final": _final(m["output"])[:120],
            "micro_ok": m["correct"], "micro_cost": m["cost"],
            "large_ok": large[i]["correct"], "large_cost": large[i]["cost"],
            "rag_ok": rag[i]["correct"], "rag_cost": rag[i]["cost"],
            "S1_rules": s1, "S1_reason": s1_reason,
            "S2_micro_verifier": v_micro, "S2_raw": s["verifier_micro"].strip()[:20], "S2_cost": s["verifier_micro_cost"],
            "S3_lite_verifier": v_lite, "S3_raw": s["verifier_lite"].strip()[:20], "S3_cost": s["verifier_lite_cost"],
            "S4_votes": votes, "S4_kind": kind, "S4_cost": s["samples_cost"],
            "S4_agree>=1": votes >= 1, "S4_agree>=2": votes >= 2, "S4_agree=3": votes == 3,
            "unparsed_verdicts": int(micro_odd) + int(lite_odd),
            "accept_all": True, "reject_all": False, "perfect": bool(m["correct"]),
        })
    rows.sort(key=lambda r: (r["bucket"], r["id"]))
    for r in rows:
        r["S2+S3_both_pass"] = r["S2_micro_verifier"] and r["S3_lite_verifier"]
        r["S2S3_cost"] = r["S2_cost"] + r["S3_cost"]

    with open(OUT / ("per_query.csv" if SPLIT == "dev" else "per_query_test.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)

    strategies = [
        ("Reference: accept all (Micro only)", "accept_all", None),
        ("Reference: always Sonnet", "reject_all", None),
        ("Reference: perfect detector", "perfect", None),
        ("S1 regex rules (production check)", "S1_rules", None),
        ("S2 Nova Micro verifier", "S2_micro_verifier", "S2_cost"),
        ("S3 Nova Lite verifier", "S3_lite_verifier", "S3_cost"),
        ("S4 self-consistency >=1/3 agree", "S4_agree>=1", "S4_cost"),
        ("S4 self-consistency >=2/3 agree", "S4_agree>=2", "S4_cost"),
        ("S4 self-consistency 3/3 agree", "S4_agree=3", "S4_cost"),
        ("Extra: S2 AND S3 both pass", "S2+S3_both_pass", "S2S3_cost"),
    ]
    wrong = sum(not r["micro_ok"] for r in rows)
    md = [f"# Confidence experiment, {SPLIT.upper()} split (n={len(rows)}, Nova Micro wrong on {wrong})\n",
          "Escalation = use the existing Sonnet answer (`large.jsonl`). Doc column = same but doc_qa escalates "
          "to `rag_large`. One query is about 1.9 accuracy points; treat differences under ~3 queries as noise.\n",
          "| Strategy | Wrong caught | Wrong accepted | Right rejected | Escalated | Verify $ | Acc after escalation | Total $ | Acc (doc→RAG) | Total $ (doc→RAG) |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for name, key, ck in strategies:
        a, b = score(rows, key, ck), score(rows, key, ck, doc_target="rag")
        md.append(f"| {name} | {a['caught']}/{wrong} | {a['wrong_accepted']} | {a['right_rejected']} | {a['escalated']} | "
                  f"{a['ver_cost']:.5f} | {a['acc']:.1%} | {a['total_cost']:.4f} | {b['acc']:.1%} | {b['total_cost']:.4f} |")

    buckets = sorted({r["bucket"] for r in rows})
    md += ["\n## Wrong caught / wrong accepted / right rejected, by bucket\n",
           "| Strategy | " + " | ".join(f"{b} (wrong {sum(not r['micro_ok'] for r in rows if r['bucket'] == b)})" for b in buckets) + " |",
           "|---|" + "---|" * len(buckets)]
    for name, key, ck in strategies[3:]:
        cells = []
        for b in buckets:
            s = score([r for r in rows if r["bucket"] == b], key, ck)
            cells.append(f"{s['caught']} / {s['wrong_accepted']} / {s['right_rejected']}")
        md.append(f"| {name} | " + " | ".join(cells) + " |")

    md.append(f"\nUnparseable verifier replies (counted as FAIL): {sum(r['unparsed_verdicts'] for r in rows)}. "
              f"S4 comparisons by kind: " + ", ".join(f"{k}={sum(r['S4_kind'] == k for r in rows)}" for k in ("number", "letter", "text")) + ".")

    md.append("\n## Per-query verdicts (✓ accept, ✗ reject)\n")
    md.append("| id | bucket | Micro correct | Sonnet correct | S1 | S2 | S3 | S4 votes | Micro final answer | Gold |")
    md.append("|---|---|---|---|---|---|---|---|---|---|")
    t = lambda x: "✓" if x else "✗"
    for r in rows:
        md.append(f"| {r['id']} | {r['bucket']} | {t(r['micro_ok'])} | {t(r['large_ok'])} | {t(r['S1_rules'])} | "
                  f"{t(r['S2_micro_verifier'])} | {t(r['S3_lite_verifier'])} | {r['S4_votes']}/3 ({r['S4_kind']}) | "
                  f"{r['micro_final'][:60].replace('|', '/')} | {r['gold'][:40].replace('|', '/')} |")

    md.append("\n## Failures to inspect\n")
    for name, key, _ in strategies[3:9]:
        wa = [r["id"] for r in rows if r[key] and not r["micro_ok"]]
        rr = [r["id"] for r in rows if not r[key] and r["micro_ok"]]
        md.append(f"- **{name}** — wrong accepted: {', '.join(wa) or 'none'}; right rejected: {', '.join(rr) or 'none'}")
    (OUT / ("summary.md" if SPLIT == "dev" else "summary_test.md")).write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[:2 + 2 + len(strategies) + 1]))


if __name__ == "__main__":
    main()
