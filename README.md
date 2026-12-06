# NeuroRoute — self-optimizing inference on AWS Bedrock

NeuroRoute picks the cheapest pathway that can answer each query, checks its own confidence, and escalates
to a stronger model only when it is unsure. Every step's cost and latency is recorded.

```
query → complexity estimator → graph (template or bounded planner) → parallel executor
      → confidence check → stop  |  escalate one tier (max 2, within the query's budget) → trace saved
```

Models: Nova Micro (small), Nova Lite (medium), Claude Sonnet 4.6 (large), Titan v2 embeddings (retrieval).


**Submission package** (deck, PDF, promo and explainer videos): [`submission/`](submission/).

## Results (benchmark of 94 questions, graded automatically against gold answers)

Held-out **test** split (42 questions, never used for tuning except one pre-registered threshold check):

| System | Accuracy | Model cost |
|---|---|---|
| Nova Micro alone | 73.8% | $0.0015 |
| Sonnet alone (fixed pipeline) | 83.3% | $0.0912 |
| Retrieve → Sonnet (fixed pipeline) | 66.7% | $0.2259 |
| **NeuroRoute** | **88.1%** | **$0.0757** |
| Oracle (cheapest correct system per question) | 92.9% | $0.0576 |

Development split (52): NeuroRoute 94.2% at $0.097; Sonnet alone 80.8% at $0.122.

**Run-to-run variation:** a second, fully fresh (uncached) run gave NeuroRoute 83.3% on test (87.2% on all 94)
at $0.174 for all 94 vs Sonnet alone 83.3% (80.9% on all 94) at $0.217. Self-consistency samples at temperature 0.7, so
answers vary between runs. With 42 test questions (one question ≈ 2.4 points), the defensible claim is:
**NeuroRoute matches or beats Sonnet-alone accuracy at about 17–20% lower cost.** Latency: see [Latency](#latency).

Per bucket (all 94): arithmetic 100%, document questions 87% (Sonnet alone 7%, retrieve→Sonnet 80%),
hard multiple choice 90%, math word problems 95%, simple facts 84% (Sonnet alone 100%).

## How each decision is made

| Decision | Where | How |
|---|---|---|
| Which model / tier | `brain/estimator.py` | Regex rules → tier A (Micro), B1 (retrieve + Lite + verifier), B2 (calculator), C (Sonnet or planner) |
| Retrieval | estimator flags | Titan-embedded index over the Alphabet Q3 2025 filings (`scripts/build_index.py`) |
| External tool | estimator flags | Safe calculator; cited evidence calculator for document math |
| Verification | `brain/confidence.py` | Rule checks + grounded verifier (B1) + **self-consistency** (tier A) |
| Budget | `brain/policy.py` | Per-query cap by difficulty; escalation refused if the next tier won't fit |
| When to stop | `controller.py` | confident · top_tier · budget · max_escalations · insufficient_evidence · tool_error |
| Graph shape | `brain/planner.py` | Hard queries: a medium model proposes a JSON graph (≤6 nodes); a validator enforces ops, deps, roles and budget, else template |

### Confidence: why self-consistency
Tier A runs the Micro answer plus 3 Micro samples (temperature 0.7) in parallel and passes only if ≥2 agree.
Chosen by an isolated experiment (`experiments/confidence/`) on the dev split, confirmed once on test:

| Strategy (test, Micro wrong on 11 of 42) | Wrong caught | Right rejected | Acc after escalation | Cost |
|---|---|---|---|---|
| Previous rule checks | 3 | 5 | 76.2% | $0.038 |
| Nova Lite as verifier | 3 | 1 | 78.6% | $0.029 |
| **Self-consistency ≥2/3** | **8** | **2** | **81.0%** | **$0.051** |
| Always Sonnet | 11 | 31 | 83.3% | $0.093 |

LLM verifiers approved non-answers ("check the official report"); agreement between
samples did not. Its limit: a model that is consistently wrong is not caught.

## Run it
```powershell
python server.py                      # demo UI, mock mode: http://127.0.0.1:8000
python server.py --live               # real Bedrock (needs: aws login --profile reportgen)
python run.py --live "your question"  # CLI: one query → full trace
python -m pytest -q eval              # unit tests
python eval/run_bench.py --systems neuroroute --conc 2   # benchmark (cached; add --no-cache for latency)
python eval/report.py --split test
```

## Layout
```
neuroroute/controller.py   the loop          neuroroute/answers.py   one answer reader for prod + grading
neuroroute/brain/          estimator · graph_builder · planner · executor · confidence · policy · decisions
neuroroute/providers/      bedrock (cache, retry, cost) · tools (retrieval, calculator) · evidence
neuroroute/storage/        SQLite traces          server.py + briefing/neuroroute_journey.html   demo UI
eval/                      benchmark runner, graders, report, tests       experiments/confidence/   confidence study
```

## Honest limits
- **Estimator is regex rules** plus one measured signal: retrieval is used only when the query's embedding matches
  the indexed documents (cosine ≥ 0.40; filing questions score 0.53–0.77, everything else ≤ 0.25). The index holds
  only two Alphabet Q3 2025 filings; any other question is answered by the models without retrieval.
- **Self-optimization is wired but unproven**: the policy only learns from externally labelled outcomes
  (`trace_store.record_feedback`), and no labels have been recorded yet.
- **No image/audio path**: the modality flag is detected and reported as unhandled.
- The bounded planner is unit-tested but no benchmark question reaches it.
- Prices in `config.py` are unverified; Sonnet 4.6 uses Sonnet 4.5 list prices.
- Gold-answer fixes are logged in `eval/GOLD_FIXES.md`; multiple-choice gold answers were not audited.

## Latency
Uncached, one query at a time, all 94 questions (`data/results/*_nocache.jsonl`), wall-clock per query:

| System | Median | p90 |
|---|---|---|
| Nova Micro alone | 6.0 s | 9.2 s |
| Sonnet alone | 5.3 s | 9.9 s |
| NeuroRoute (all) | 4.0 s | 26.1 s |
| — calculator (B2) | ~0 s | |
| — Sonnet / planner (C) | 3.2 s | |
| — retrieve + Lite + verifier (B1) | 1.8 s | |
| — tier A with self-consistency | 23.7 s | |

The tier-A figure is **throttling, not model time**: a single fresh tier-A query measured 3.2 s end to end
(four parallel Micro calls ≈ 2.0–2.6 s each, plus a 0.7 s Sonnet escalation). Under a benchmark load the four
parallel calls exceed this account's on-demand Bedrock rate limit and wait in back-off. Fixes: a Bedrock quota
increase, or fewer concurrent samples. Step latencies in traces exclude back-off; the table above is wall-clock.
