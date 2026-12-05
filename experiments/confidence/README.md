# Confidence-signal experiment (isolated, DEV split only)

Question: which confidence strategy best separates right from wrong Nova Micro answers, and what accuracy
and cost would NeuroRoute get if it escalated every rejected answer to Sonnet?

Nothing here changes production code or data. Production modules are imported read-only
(`config.PRICES`, the AWS client, `confidence.check`, `estimator.estimate`, `eval.graders._final`).

## Run

    python experiments/confidence/collect.py    # new Bedrock calls, cached in out/cache/ (rerun is free)
    python experiments/confidence/analyze.py    # no API calls; writes out/per_query.csv and out/summary.md

## Inputs
- `data/bench.jsonl` (dev rows): questions; gold answers are read **only** in `analyze.py`, for scoring.
- `data/results/small.jsonl`: the cached Nova Micro answers being judged.
- `data/results/large.jsonl`, `rag_large.jsonl`: the answer and cost used when a strategy escalates.

## Strategies
- **S1** production `confidence.check` on a one-node graph. `document` / `arithmetic` contracts are treated as
  `general`, because their extra checks look for retrieve/calculator steps these answers never had.
- **S2 / S3** Nova Micro / Nova Lite verifier, temperature 0, prompt = question + proposed answer only:
  "Is the proposed answer correct? Reply with exactly one word: PASS or FAIL." Anything not starting with PASS = FAIL.
- **S4** three extra Nova Micro samples of the original prompt at temperature 0.7. Final answers are normalised
  (choice letter / last number / lower-cased text); accept when ≥k of 3 agree with the original (k = 1, 2, 3 reported).
- **Extra** S2 AND S3 both PASS.
- References: accept all, always Sonnet, perfect detector.

## Metrics
Wrong caught, wrong accepted, right rejected, verification cost, accuracy after escalation, total cost
(Micro + verification + Sonnet on rejected). The doc→RAG columns escalate doc_qa to `rag_large` instead.

## Known limits
- n = 52, 19 wrong: one query ≈ 1.9 accuracy points.
- The doc_qa Micro and Sonnet answers were produced without the filings, so escalation there can rarely fix
  the answer; read that bucket for detection, not accuracy.
- Free-text agreement in S4 is a string match with containment; it undercounts paraphrases.
- Prices are `config.PRICES` (unverified).
- Choosing k for S4 on dev is tuning; confirm any chosen strategy once on the test split afterwards.
