# NeuroRoute: submission direction, December 4

## Decision

Build a bounded adaptive inference engine with an inspectable execution graph. Show its most distinctive behavior on document analysis and calculation, while retaining the mixed benchmark as a generalization check. A working submission is an engineering target; winning cannot be assigned a reliable probability from the available evidence.

## What the audit establishes

- The current development result is 41/52 correct at $0.1193, versus Sonnet 42/52 at $0.1216. It does not establish a useful cost-quality advantage.
- General trivia has no reliable automated correctness signal. A fluent response passing formatting checks is not proven correct.
- The multiple-choice checker incorrectly allowed only A-D. It now accepts only option labels actually present in the query, including E-J.
- The current planner selects between two retrieval recipes. This is bounded strategy selection, not arbitrary per-query graph synthesis.
- Budget checks estimate the next attempt's cost; they are not strict hard spend caps. The first attempt and individual nodes are not admitted against a token-based reserve.
- Cached response timings and uncached end-to-end timings cannot be compared. Earlier latency claims should be withdrawn until measured consistently.
- Existing document QA grading uses substrings, which can pass incomplete or wrong answers. Numeric grading accepts a 1% error. Audit grading before drawing conclusions.
- The test split has already influenced earlier discussion of failure patterns. Preserve it as a regression set; use an additional untouched sample for the final generalization claim if time permits.

## Architecture to finish

Input -> request specification -> plan compiler -> validated graph -> executor -> evidence assessment -> repair or return.

The request specification describes required capabilities, requested answer fields, risk and budget. Rules handle obvious inputs; one small model call handles ambiguous or multi-step requests. The plan compiler uses short templates for common paths and a small model to emit JSON nodes for exceptional tasks. A validator enforces an allowlist, acyclic dependencies, maximum six nodes, required evidence and spending limits before execution.

The executor uses the existing Bedrock and tool adapters. Nodes can be retrieval, extraction, calculation, answer generation, or verification. Results carry source IDs and costs. The repair controller repeats only the failed operation when possible: missing evidence -> broader retrieval; numeric transformation -> calculator; unresolved reasoning -> stronger model. Limit repair to two attempts. Missing facts after exhaustion produce an explicit insufficient-evidence result.

Keep the existing controller and executor. Extend their contracts rather than replacing the repository.

## A demonstration worth showing

Use real indexed documents and questions verified against those documents. Ask for two reported numbers and a derived percentage. Display retrieval, extraction, calculation and cited answer as separate graph nodes. Change the question to require another field and show the graph change. Remove a required source and show that the system retrieves again or abstains instead of fabricating a number. Use a clearly labelled fault-injection toggle for the missing-source demonstration.

The impressive event is the visible repair of a failed evidence requirement with an accurate answer or an honest abstention. A graph animation without these behaviors is insufficient.

## Evidence and self-optimization

For document tasks, assess requested-field coverage, citation existence, source support and numerical transformations separately. Source support judged by a model remains uncertain. Display the checks, not a fabricated probability of correctness. Calibrate a scalar confidence only if there are enough labelled outcomes to evaluate it.

Record policy versions. Update route preferences using development labels or deterministic checks, then freeze the policy for evaluation. Never train on verifier passes or held-out answers. Replay the same development workload before and after a policy update and evaluate the frozen update on unseen questions. Existing feedback storage is the foundation, not evidence that the system improves yet.

## Build order and gates

1. Repair evaluation: exact option validation, manually checked grading fixtures, distinct cached replay versus live latency, and visible API errors. Gate: the same answer gets the same grade across systems.
2. Complete one rich document/calculation path with source IDs and structured extraction. Gate: several manually verified examples succeed; missing data leads to abstention.
3. Implement bounded JSON graph generation and validation. Gate: at least two query structures generate different node dependencies; invalid plans fail safely.
4. Implement failure-specific repair and preflight spend estimates per node. Gate: trace shows why a repair happened, its cost, and the stopping reason.
5. Run a small labelled development experiment against Sonnet with equal access to tools/evidence and a simple cascade. Gate: report quality, total estimated cost and actual live elapsed time, including planning, verification and retries.
6. Build the dashboard, then freeze the implementation and evaluate once on the final sample. December 5 is primarily evaluation and presentation; December 6 is submission and fixes only.

## Scope and success criteria

Use three Bedrock model roles, retrieval and calculator. Keep SQLite. Add image input only after the core path is complete; do not silently drop attachments. Audio must be explicitly unsupported unless implemented. Ask organizers about multimodal requirements without treating their absence from Expected Output as an exemption.

Precommit the target before final testing: quality comparable to the strongest fair fixed pipeline with a meaningful cost reduction, and visible genuine escalation and graph generation. Report absolute counts and uncertainty for small samples. If this fails, report the measured tradeoff rather than selecting a flattering baseline. No claim of a 90% winning probability is justified.
