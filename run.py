"""Run one query through NeuroRoute and print the full trace.

  python run.py "What does responsibility mean?"
  python run.py --force-fail A "What does responsibility mean?"    # test escalation
  python run.py --live "..."                                       # real Bedrock (needs `aws login`)
  python run.py --history                                          # last saved runs
"""
import argparse
import asyncio
import os
import sys


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("query", nargs="?")
    ap.add_argument("--live", action="store_true", help="real Bedrock calls instead of mock")
    ap.add_argument("--force-fail", default="", help="tiers whose confidence check must fail, e.g. A,B1")
    ap.add_argument("--history", action="store_true")
    a = ap.parse_args()

    # Set env before importing the package so config picks it up.
    os.environ["NEUROROUTE_MODE"] = "live" if a.live else os.getenv("NEUROROUTE_MODE", "mock")
    if a.force_fail:
        os.environ["NEUROROUTE_FORCE_FAIL"] = a.force_fail

    from neuroroute import controller
    from neuroroute.contracts import Query
    from neuroroute.storage import trace_store

    if a.history:
        print(f"{'id':12} {'mode':5} {'1st':3} {'end':3} esc ok {'cost $':>10} {'ms':>6}  query")
        for r in trace_store.recent(15):
            print(f"{r[0]:12} {r[1]:5} {r[2]:3} {r[3]:3} {r[4]:>3} {r[5]:>2} {r[6]:>10.6f} {r[7]:>6.0f}  {r[8]}")
        return
    if not a.query:
        ap.error("give a query, or --history")

    trace = asyncio.run(controller.run(Query(a.query)))

    print(f"\nQUERY  {trace.query.text}")
    print(f"MODE   {trace.mode}    estimator {trace.estimator_ms:.2f} ms")
    for i, at in enumerate(trace.attempts):
        r = at.route
        print(f"\n-- attempt {i + 1}: tier {at.graph.tier}  (decided by {r.source}: {r.reason})")
        print(f"   flags: {vars(r.flags)}")
        print(f"   proof contract: {r.contract}  graph: {at.graph.source}")
        print("   nodes: " + " | ".join(f"{s.id}:{s.op}{'(' + s.role + ')' if s.role else ''}<-{','.join(s.deps) or '-'}"
                                        for s in at.graph.steps) + f"  answer={at.graph.answer_step}")
        for s in at.results:
            model = (s.model or s.op).split(":")[0]
            err = f"  ERROR {s.error}" if s.error else ""
            print(f"   step {s.step_id} {s.op:10} {model:42} {s.latency_ms:7.0f} ms  ${s.cost_usd:.6f}{err}")
        c = at.confidence
        print(f"   confidence: {'PASS' if c.passed else 'FAIL'} score={c.score}  {c.reason}")
        d = at.decisions
        print(f"   decisions: models={d['which_models']} retrieval={d['retrieval']} tool={d['tool']} "
              f"verifier={d['verifier']} vision/audio={d['vision_audio']['modality']} "
              f"budget=${d['budget_usd']} spent=${d['spent_usd']}")
    print(f"\nANSWER ({trace.final_tier}): {trace.final_answer}")
    print(f"TOTAL  ${trace.total_cost_usd:.6f}   {trace.total_latency_ms:.0f} ms   "
          f"escalations={len(trace.attempts) - 1}   stop={trace.stop_reason}   saved to data/traces.sqlite")


if __name__ == "__main__":
    sys.exit(main())
