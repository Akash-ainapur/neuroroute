# Gold-answer fixes (2026-12-05)

Candidates were the non-multiple-choice questions that at least 4 of the 5 systems got wrong. Each change was
approved by the developer before being applied. Originals: `data/bench_before_goldfix.jsonl`,
`data/results_before_goldfix/`.

| id | split | change | reason |
|---|---|---|---|
| d07cb648e7 | test | gold → `Sarah`, `Sarai` | Dataset gold listed Eureka TV characters for "wife of Abraham and mother of Isaac". |
| 3fdb78b637 | test | removed | "The first Apollo moon landing?" accepts both "Apollo 11" and "July 20, 1969". |

Checked and left unchanged: the Klaxons, Clangers, Gilbert and Sullivan and kittel questions (Sonnet is graded
correct, so the gold works); the document questions on EPS, free cash flow and net income (the gold figures are in the indexed filings).
Multiple-choice gold answers (MMLU-Pro) were not audited.
