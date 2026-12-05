"""Build data/bench.jsonl: labelled queries with gold answers, five buckets, fixed seed.

  python scripts/build_benchmark.py
Sources: TriviaQA (simple facts), synthetic arithmetic (tool), GSM8K (math word problems),
MMLU-Pro (hard multiple choice), hand-written questions over the Alphabet Q3 2025 8-K (document QA).
"""
import hashlib
import json
import random
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
rng = random.Random(7)
FMT = "\n\nEnd with a final line in the form 'Answer: <answer>'."


def rows(ds, cfg, split, n, off):
    u = (f"https://datasets-server.huggingface.co/rows?dataset={ds}&config={cfg}"
         f"&split={split}&offset={off}&length={n}")
    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
    return [r["row"] for r in json.load(urllib.request.urlopen(req, timeout=60))["rows"]]


out = []


def add(bucket, query, gold, grader):
    qid = hashlib.sha1(query.encode()).hexdigest()[:10]
    out.append({"id": qid, "bucket": bucket, "query": query, "gold": gold, "grader": grader,
                "split": "dev" if int(qid, 16) % 10 < 6 else "test"})


# 1. simple facts
pool = rows("mandarjoshi/trivia_qa", "rc.nocontext", "validation", 100, rng.randrange(0, 5000))
for r in rng.sample(pool, 20):
    add("simple_fact", r["question"] + FMT, r["answer"]["aliases"][:8], "alias")

# 2. arithmetic (tool use)
for _ in range(20):
    a, b, c = rng.randint(100, 9999), rng.choice([0.12, 0.18, 0.25, 1.5, 3, 7, 12]), rng.randint(10, 500)
    op1, op2 = rng.choice(["*", "+"]), rng.choice(["+", "-"])
    expr = f"{a} {op1} {b} {op2} {c}"
    add("arithmetic", f"What is {expr}?" + FMT, [str(round(eval(expr), 4))], "numeric")

# 3. math word problems
for r in rng.sample(rows("openai/gsm8k", "main", "test", 100, rng.randrange(0, 1200)), 20):
    add("math_word", r["question"] + FMT, [r["answer"].split("####")[-1].strip().replace(",", "")], "numeric")

# 4. hard multiple choice
hard = []
for off in (0, 2500, 5000, 7500, 10000):
    hard += [r for r in rows("TIGER-Lab/MMLU-Pro", "default", "test", 100, off)
             if r["category"] in ("math", "physics", "engineering", "chemistry")]
for r in rng.sample(hard, 20):
    opts = "\n".join(f"{chr(65 + i)}. {o}" for i, o in enumerate(r["options"]))
    add("hard_mcq", f"{r['question']}\nOptions:\n{opts}" + FMT.replace("<answer>", "<letter>"),
        [r["answer"]], "letter")

# 5. document QA over the Alphabet Q3 2025 8-K (gold verified by grep against the filing)
P = "According to Alphabet's Q3 2025 earnings report, "
docqa = [
    ("what were consolidated revenues?", ["102.3", "102,346"], "contains_any"),
    ("what were Google Cloud revenues?", ["15.2 billion", "15,157", "15.16"], "contains_any"),
    ("what was Google Cloud's operating income?", ["3,594", "3.6 billion", "3.59"], "contains_any"),
    ("what was net income?", ["34,979", "35.0 billion", "$35 billion", "34.98"], "contains_any"),
    ("what were diluted earnings per share?", ["2.87"], "contains_any"),
    ("how large was the Google Cloud backlog at the end of the quarter?", ["155 billion", "$155"], "contains_any"),
    ("what was the operating margin?", ["30.5"], "contains_any"),
    ("what was the operating margin excluding the European Commission fine?", ["33.9"], "contains_any"),
    ("what range of 2025 capital expenditures does the company expect?", ["91", "93"], "contains_all"),
    ("how large was the European Commission fine?", ["3.5 billion", "$3.5"], "contains_any"),
    ("what were Google Search & other revenues?", ["56,567", "56.6"], "contains_any"),
    ("what were YouTube ads revenues?", ["10,261", "10.3 billion", "10.26"], "contains_any"),
    ("by what percentage did Google Services revenues increase?", ["14%"], "contains_any"),
    ("what was free cash flow for the quarter?", ["24,461", "24.5 billion", "24.46"], "contains_any"),
    ("by how many million dollars did Google Cloud revenues increase year over year (15,157 vs 11,353)?",
     ["3,804", "3.8 billion"], "contains_any"),
]
for q, gold, g in docqa:
    add("doc_qa", P + q, gold, g)

(ROOT / "data").mkdir(exist_ok=True)
with open(ROOT / "data" / "bench.jsonl", "w", encoding="utf-8") as f:
    for r in out:
        f.write(json.dumps(r) + "\n")
from collections import Counter
print(len(out), "queries", dict(Counter(r["bucket"] for r in out)), dict(Counter(r["split"] for r in out)))
