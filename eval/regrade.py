"""Re-grade every stored result with the current graders (no API calls).

  python eval/regrade.py

Backs up data/results/ to data/results_pregrade/ first (once), then rewrites each row's `correct` field
and prints every row whose grade changed so the change can be inspected.
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from eval.graders import grade  # noqa: E402

RESULTS, BACKUP = ROOT / "data" / "results", ROOT / "data" / "results_pregrade"
bench = {q["id"]: q for q in map(json.loads, (ROOT / "data" / "bench.jsonl").read_text(encoding="utf-8").splitlines())}
if not BACKUP.exists():
    shutil.copytree(RESULTS, BACKUP)
for f in sorted(RESULTS.glob("*.jsonl")):
    rows = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
    changed = []
    for r in rows:
        q = bench[r["id"]]
        new = grade(q["grader"], q["gold"], r["output"])
        if new != r["correct"]:
            changed.append((r["id"], r["split"], q["bucket"], r["correct"], new))
            r["correct"] = new
    f.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    print(f"{f.stem:11} {len(changed):2} changed  " + "; ".join(f"{i}[{s}/{b}] {o}->{n}" for i, s, b, o, n in changed))
