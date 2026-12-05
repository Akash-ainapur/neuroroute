# NeuroRoute — Technical Handoff for Expert Review

> **Purpose of this document:** source material for a one-page briefing website. An experienced AI/ML infrastructure engineer should understand the whole project in **under 3 minutes**, then spend the rest of the session giving advice.
> **Status as of 2026-12-02:** planning only. **No code exists.** The repo contains 3 markdown files: `PROBLEM_STATEMENT.md`, `RESEARCH.md`, `DECISIONS.md`.

### Provenance labels (used throughout)
| Label | Meaning |
|---|---|
| **[USER]** | The builder's own idea or statement |
| **[AI]** | Suggested by the AI assistant during planning |
| **[CONFIRMED]** | Explicitly agreed by the builder |
| **[AI-RECORDED]** | AI proposal written into `DECISIONS.md`; builder did not object but never explicitly approved |
| **[UNVALIDATED]** | Assumption not tested against real systems, prices, or data |
| **[OPEN]** | Not yet decided |

---

## 0. The 3-minute version (put this at the top of the page)

- **What:** A hackathon project. Build an inference system that picks the cheapest pathway for each query: model, retrieval, tools, verification. When it isn't confident, it escalates to a stronger pathway.
- **Constraints:** solo, 5 days, Python, AWS Bedrock models only. The frontend comes last.
- **Objective [CONFIRMED]:** constrained optimization. Minimize cost and latency **subject to** quality ≥ the always-use-the-big-model baseline.
- **Design:**
  - A cheap 3-stage estimator picks tier A, B or C.
  - A or B runs a fixed recipe; C uses an LLM planner that builds a step graph.
  - A parallel executor runs the steps, then a confidence check runs.
  - On failure, it escalates one tier (max 2 escalations). Every step is cost-logged.
- **Proof plan:** a 300-question locked test set, split into 5 equal buckets. Compared against always-small, always-large and always-large+RAG.
- **Biggest risk:** the confidence check. Bedrock models mostly don't expose token log-probs. Our signals (self-agreement, LLM verifier) may not track correctness, and then escalation is noise.
- **What we need from the expert:**
  1. How to build a confidence signal that actually works.
  2. Whether to estimate "difficulty" or predict "per-tier quality".
  3. How to design an evaluation that a skeptical judge accepts.

---

## 1. Problem statement, constraints, criteria, deliverables

### 1.1 Problem statement (verbatim summary of organizer text)
Fixed `Input → Model → Output` pipelines waste compute on easy inputs and under-serve hard ones. The task is to build a system that **designs its own computational pathway per input**. It must decide:
- which model to run;
- whether retrieval is needed;
- whether vision/audio processing is needed;
- whether to call an external tool;
- whether another model should verify the answer;
- **how much compute budget to allocate;**
- **when to stop reasoning.**

**Required architecture:**
```
Input → Complexity Estimator → Model/Tool Graph Generation → Execution → Confidence Check → Escalation/Termination
```

**Organizer example:**

| Request type | Pathway | Latency |
|---|---|---|
| Easy | Small model | 120 ms |
| Moderate | RAG + medium model | 600 ms |
| High-risk | Multiple models + verification | 2.5 s |

**Expected output (the only success criteria given):**
1. At least 3 computational components/models
2. Dynamic routing
3. Confidence estimation
4. Cost/latency tracking
5. Automatic escalation
6. **Measurable improvement over a fixed pipeline**

### 1.2 What is NOT in the organizer text
- **No scoring rubric or evaluation weights.** The organizers didn't provide them (the builder referred to "rules and evaluation text"; the only text in the record is the above).
- **No domain or scenario.** The builder noticed and raised this [USER].
- **No dataset, metric definition, or demo format.**
- The project title says **"Self-Optimizing"**, but the text never defines what "self-optimizing" means.

### 1.3 Builder constraints [USER, CONFIRMED]
- Solo, **5 days**
- **Python**
- **AWS Bedrock only** (whatever models are available there)
- Polished frontend deferred ("we will beautify later")

---

## 2. Builder's understanding and how it evolved

| Stage | Builder's thinking | What changed it |
|---|---|---|
| 1 | [USER] "Stop always using the expensive model. Use small, fast models for simple queries (e.g. *'meaning of Responsibility'*) and RAG + tools + a strong model for hard ones (e.g. *'compare Alphabet's last two earnings calls and predict their next big bet'*)." | Correct core intuition. |
| 2 | [USER] Proposed flow: estimator (RouteLLM) → if simple, small model and **skip the planner**; if complex, plan a graph and execute. Admitted: "confidence check — I have no idea how to approach this." | [AI] corrections: the estimator must be cheap; it should output capability flags, not just "simple/complex"; escalation must loop back. |
| 3 | [USER] Asked: "Are we trying to make the answer right or save compute?" | [CONFIRMED] Constrained optimization: match big-model quality at the lowest compute. Shift compute from easy queries to hard and high-risk ones. |
| 4 | [USER] Pushed back: "No scenario is given. What am I building this for?" | [AI] Treat it as a **general-purpose engine**. Benchmark on a mixed workload. Use a pluggable financial-analysis scenario only for the demo. [AI-RECORDED] |
| 5 | [USER] Proposed code structure: a controller calls the estimator; a "core brain" folder holds the estimator, models, graph executor and confidence checker; a DB plus connector saves the result after the confidence check. | [AI] refinements: the controller owns the escalation loop; model clients and tools are infrastructure, not brain; log **every attempt**, not just the final result; SQLite instead of a DB server; a graph builder was missing. |

**Pattern worth noting:** most of the concrete architecture and all six "grill" resolutions came from the AI. The builder's own contributions are the core intuition, the skip-the-planner gate, the "no scenario" challenge, the objective question, and the initial module split.

---

## 3. Proposed architecture and reasoning

### 3.1 Runtime flow [AI, builder accepted direction]
```
[0] Modality check (code)   image/audio → convert to text first
[1] Estimator               Stage 0 rules (<1 ms)
                            → Stage 1 local embedding + kNN/logistic regression (~10 ms)
                            → Stage 2 Nova Micro JSON flags, only if Stage 1 is unsure
                            outputs {difficulty, needs_retrieval, needs_tool, modality, risk}
                            (in parallel: speculatively start the tier A answer)
[2] Graph builder           A  : small_llm
                            B1 : retrieve → medium_llm
                            B2 : tool → small_llm
                            B3 : vision → medium_llm
                            C  : LLM planner → custom DAG
[3] Executor                runs DAG nodes in parallel where independent; fills $n placeholders
[4] Confidence check        per-tier checks; stricter when risk flag is high
[5] Pass → return + log     Fail → escalate one tier (max 2 escalations)
```
**Planner node menu (tier C):** `small_llm, medium_llm, large_llm, retrieve, web_search, calculator, vision, asr, verifier`

**Model mapping [AI, UNVALIDATED availability]:**

| Role | Model |
|---|---|
| Small | Amazon Nova Micro |
| Medium | Nova Lite or Claude Haiku |
| Large | Claude Sonnet |
| Embeddings | Titan |
| Retrieval | Local FAISS index |
| UI | Streamlit |

### 3.2 Code structure [USER idea, AI refined]
```
neuroroute/
  contracts.py      data shapes: Query, Route, Graph, Step, StepResult, Confidence, Trace
  config.py         model IDs, prices, thresholds
  controller.py     owns the loop: estimate → build → execute → check → escalate/stop → save
  brain/            estimator.py, graph_builder.py, executor.py, confidence.py   (pure logic)
  providers/        bedrock.py (cache, retry, semaphore, cost), tools.py (retrieve, calc, search)
  storage/          trace_store.py (SQLite: runs + steps tables)
eval/               datasets, baselines.py, run_benchmark.py, report.py
app/                streamlit_app.py
scripts/            check_bedrock.py
```
**Rule:** imports only go downward: `app/eval → controller → brain → providers`.

### 3.3 Decisions and reasoning

| # | Decision | Reasoning | Source |
|---|---|---|---|
| A1 | Route **and** cascade: estimate first, check after, escalate on failure | Routing alone commits blind; cascading alone pays twice on hard queries | [AI], from the Moslem & Kelleher 2026 survey and Cascade Routing (Dekoninck et al.) |
| A2 | The planner runs **only** for tier C; A and B use fixed templates | Planning every query costs an LLM call. FlowBank (2026) shows precomputed workflows work. | Gate idea [USER]; templates [AI] |
| A3 | Estimator outputs capability flags, not one difficulty score | The problem statement asks for separate retrieval/tool/vision/verification decisions | [AI] |
| A4 | Use our own estimator, not RouteLLM's `mf` router | RouteLLM needs an OpenAI key for embeddings, routes only between 2 models, and has been unmaintained since Aug 2024 | [AI] |
| A5 | Risk is a separate flag from difficulty | An easy question can still be high-stakes (medical, legal, financial) | [AI] |
| A6 | Planner format follows LLMCompiler/ReWOO: JSON DAG with `$n` placeholders, one planning call | About 5× fewer tokens than ReAct; independent nodes can run in parallel | [AI] |
| A7 | Speculative tier A execution alongside the estimator | Keeps added routing latency on easy queries near 0; the wasted Nova Micro call is cheap | [AI-RECORDED] |
| A8 | Self-consistency: 2 samples in parallel, a 3rd only on disagreement | Bounds latency; cost is small relative to the large model | [AI-RECORDED] |
| A9 | Max 2 escalations | Bounds worst-case latency and cost | [AI-RECORDED] |
| A10 | Trace every attempt to SQLite | The cost of failed attempts must appear in results | [USER] wanted a DB; scope [AI] |
| A11 | Disk-cache every LLM call; semaphore plus backoff; $50 budget alert | Reruns are free; prevents throttling surprises | [AI-RECORDED] |

---

## 4. How the core mechanisms are supposed to work

### 4.1 Query complexity estimation
- **Stage 0, rules:** file type gives modality. Regexes catch live-data words ("now", "today", "latest", "price"), math patterns, risk keywords and length.
- **Stage 1, local classifier:** a sentence-embedding model plus kNN or logistic regression. No network call.
- **Stage 2, Nova Micro:** returns JSON flags, called only when Stage 1's confidence margin is low.
- **Training labels (Adaptive-RAG method) [AI-RECORDED]:** on about 500 train-split questions, run the cheapest tier first. The label is the cheapest tier that answers correctly; ties go to the simpler tier.
- ⚠ Adaptive-RAG reported **only about 54% classifier accuracy** for this kind of labeling. The design leans on the confidence check to catch misroutes.

### 4.2 Model selection and routing
- The tier determines the model (table in 3.1).
- Within tier C, the planner picks models per node from the menu.
- There is **no per-query model scoring** (unlike Microsoft Foundry or Bedrock Intelligent Prompt Routing, which predict quality per model).

### 4.3 Confidence estimation [mostly OPEN]
Candidate signals:
- rule checks (format, empty answer, refusal);
- self-consistency (agreement across samples);
- a grounding check (is the answer supported by retrieved text?);
- a verifier model (AutoMix-style).

**Token log-probs are assumed to be unavailable on most Bedrock models [UNVALIDATED].**

- Per-tier thresholds will be tuned on the 100-question dev split.
- **Not designed yet:** exact signals per tier, how they are combined, and how answers to open-ended questions are compared for "agreement".

### 4.4 Escalation and termination
On a failed check, go one tier up (A → B → C), with at most 2 escalations. "When to stop reasoning" is implemented **only** as the escalation cap plus passing the confidence check.

### 4.5 "Self-optimization" ⚠
**Nothing in the current design optimizes itself at runtime.**
- Thresholds are tuned offline on dev data.
- Logs are stored but never fed back.
- An online loop is **not designed** [OPEN]: for example, re-calibrating thresholds from traces, or retraining the Stage 1 classifier on escalation outcomes.

---

## 5. Status: implemented / planned / undecided

### Implemented
**Nothing.** There is no code, environment, Bedrock access check or dataset download yet.

### Planned (5-day schedule) [AI-RECORDED]

| Day | Work |
|---|---|
| D1 | Contracts, end-to-end stub skeleton, Bedrock client (cache, backoff), logger, baselines, `check_bedrock.py`, quota requests |
| D2 | Estimator, tiers A/B, retrieval |
| D3 | Confidence checks, escalation, tier C planner |
| D4 | Benchmark run on the locked test set, charts |
| D5 | Streamlit UI, demo, README |

**Cut order if behind:**
1. Multimodal
2. Plan caching
3. Bedrock IPR baseline
4. Replanning

### Undecided [OPEN]
- Confidence signal design (see 4.3)
- Grading method: exact match vs LLM judge; judge model choice; judge bias
- Retrieval corpus for HotpotQA and the demo scenario
- Whether any benchmark bucket actually exercises tier C
- How the "risk" flag is defined and labeled
- One pre-committed headline number and its win/fail criteria
- Ablations (does each component earn its cost?)
- A live-demo fallback (cached replays)
- Whether "self-optimizing" requires an online feedback loop
- The build spec was presented but **never explicitly approved**

---

## 6. Unvalidated assumptions

| # | Assumption | Why it matters |
|---|---|---|
| U1 | Nova Micro, Nova Lite, Haiku, Sonnet and Titan are all enabled in one region on the builder's account | The whole model ladder depends on it. The AWS tooling connection failed during planning, so nothing was checked. |
| U2 | Sonnet costs about 100× Nova Micro per call | All the escalation economics (break-even around 97% escalation) rest on this ratio |
| U3 | Bedrock quotas allow running a benchmark of about 2,000+ calls in hours | Benchmark day could fail on throttling |
| U4 | Bedrock models don't expose log-probs | It rules out the cheapest confidence signal |
| U5 | Nova Micro latency fits a "fast tier" (the organizer example says 120 ms) | Real Bedrock round-trip latency for any model may be several hundred ms; the 120 ms example may be unreachable |
| U6 | Self-agreement and LLM verifiers correlate with correctness well enough to drive escalation | It is the core of the system. It is untested. |
| U7 | A local embedding classifier trained on about 500 labels beats chance at tier prediction | Adaptive-RAG got about 54% with more data |
| U8 | The benchmark datasets (GSM8K, MMLU, HotpotQA) separate small and large models enough to show savings | If Nova Micro is already near Sonnet on them, there's nothing to save. If neither does well, nothing to show. |
| U9 | The full benchmark costs under $50 | Budget guardrail |
| U10 | Speculative tier A execution adds negligible cost | It holds only if the cost ratio (U2) holds |
| U11 | An LLM planner reliably produces valid JSON DAGs | Tier C reliability |

---

## 7. Critical review: what we might be getting fundamentally wrong

1. **The confidence check is the whole system, and it has the least design.**
   - Routing mistakes are acceptable only if the check catches them.
   - Without log-probs, the candidate signals have known problems:
     - Self-consistency measures agreement, not correctness: small models agree confidently on wrong answers.
     - It is ill-defined for free-text answers.
     - LLM verifiers share blind spots with the model they verify.
   - If the check's precision and recall are poor, either everything escalates (no savings) or errors slip through (quality falls below baseline). **No experiment is planned to measure check quality on its own before building on it.**

2. **"Complexity" may be the wrong target.**
   - The industry routers we studied (RouteLLM, Bedrock IPR, Microsoft Foundry) predict **"will the cheap model's answer be good enough"**, not "how hard is this question".
   - Our labels approximate that, but the flags (`difficulty`, `risk`) are hand-defined concepts that may not line up with where Nova Micro actually fails.

3. **The benchmark may not test the expensive parts.**
   - GSM8K and MMLU are answered by a single model call, with no retrieval or planning needed.
   - HotpotQA (distractor setting) already supplies the paragraphs, so "retrieval" there is artificial.
   - The custom high-risk bucket is written and graded by the builder, which makes it self-graded.
   - **Tier C, the planner (the most novel part), might be exercised by zero test questions.** Then the headline result says nothing about graph generation.

4. **The headline comparison may be against the wrong baseline.**
   - "Always-Large+RAG" runs retrieval on math and trivia, where it hurts or adds noise. That flatters us.
   - The baseline a practitioner would actually compare against is a **simple cascade** (small → large on failure) or **Bedrock IPR**. Bedrock IPR is first on the cut list.
   - If NeuroRoute can't beat a 20-line cascade, the estimator and planner aren't earning their complexity.

5. **Escalation is undifferentiated.**
   - If tier B failed because retrieval returned nothing useful, moving to C (a bigger model or planner) may not help.
   - Escalation restarts the attempt rather than reusing partial results.
   - No failure-type-aware escalation is designed.

6. **"Self-optimizing" is not addressed.**
   - The title promises it; the design is a static tuned policy.
   - A judge may read this as missing the brief.

7. **Problem statement items that are thin or missing in the design:**
   - "How much computational budget to allocate": no explicit budget knob or per-query budget, only tiers.
   - Vision/audio: first on the cut list, yet named explicitly in the brief.

8. **Latency claims may not survive contact with Bedrock.**
   - Network round-trip time, cold starts and throttling.
   - The p95 under escalation: a tier A → B → C path is roughly 3 sequential pipelines.
   - The organizer's 120 ms / 600 ms / 2.5 s example may not be achievable on hosted Bedrock models.

9. **Scope vs time.**
   - In 5 days solo: estimator with a trained classifier, 4+ tiers, a DAG planner, a parallel executor, a multi-signal confidence check, retrieval index, benchmark harness with 4 baselines, dashboard with a mix slider.
   - That is a lot. The plan has a cut order but no **minimum viable proof** defined.

10. **Grading is undecided.** If an LLM judge grades free-text answers and the judge is Claude, it may favor Claude-tier answers. That biases the comparison against Nova-served answers.

---

## 8. Questions only an experienced practitioner can answer well

### Confidence and escalation
1. In production cascades without log-probs, which confidence signal has actually worked: self-consistency, a trained verifier, a small reward model, or task-specific heuristics? How do you measure a check's precision and recall before trusting it?
2. Is it better to escalate on a calibrated score with a threshold, or on hard rule failures only? How do you stop "escalate everything" drift?
3. Should escalation be failure-type-aware (e.g. retrieval failure leads to re-retrieval, not a bigger model)?

### Routing
4. Do real routers predict difficulty, or per-model expected quality? With about 500 labeled examples, what estimator design is realistic?
5. Is a learned estimator even worth it at this scale, compared with a plain cascade (always try small first)? Where does the break-even sit?

### Bedrock and infrastructure realities
6. Realistic p50 and p95 latency for Nova Micro, Nova Lite, Haiku and Sonnet on Bedrock. Is a 120 ms "easy path" achievable at all?
7. Quota and throttling pitfalls for running about 2k+ calls in a few hours; are cross-region inference profiles worth it?
8. Do any Bedrock models expose log-probs, or offer a usable proxy?

### Graph generation
9. Is an LLM-generated DAG worth it for a hackathon, compared with 4 to 6 fixed workflow templates chosen by the router? When does dynamic planning beat a template library?

### Evaluation
10. What evaluation would convince you that a router beats a fixed pipeline? Which baseline, which datasets, which metric (cost at equal accuracy, or the area under the cost-quality curve)?
11. How do you grade free-text answers without judge bias toward the large model's style?
12. What does "self-optimizing" mean to a practitioner: online threshold calibration, bandit routing, learning from traces? What's the minimal credible version?

---

## 9. The three decisions we most need expert advice on

1. **Confidence signal design.** Which signal (or combination) to use per tier, without log-probs, and how to validate it on the dev set before building escalation on top. *Everything else depends on this.*
2. **Estimator target and scope.**
   - Hand-defined complexity flags vs a "will the small model succeed?" predictor vs no learned estimator (a plain cascade plus rules).
   - Plus: is a dynamic tier C planner worth building, or should we use fixed templates?
3. **Evaluation design and headline claim.**
   - Which baseline is fair and hard (always-large, simple cascade, Bedrock IPR).
   - Which workloads actually exercise retrieval and planning.
   - The grading method.
   - The one number we pre-commit to.

---

## 10. How we plan to measure and demonstrate effectiveness

### Baselines [AI-RECORDED]
| Baseline | Role |
|---|---|
| Always-Small (Nova Micro) | Quality floor |
| Always-Large (Sonnet) | Production default |
| **Always-Large+RAG** | **Current headline comparison** (see critique 7.4) |
| Bedrock Intelligent Prompt Routing | Industry baseline; first to be cut |

### Workload [AI-RECORDED]
5 equal buckets:
1. Easy facts
2. Math reasoning (GSM8K)
3. Hard knowledge (MMLU)
4. Multi-hop retrieval (HotpotQA)
5. High-risk (custom, builder-written gold answers)

Results are reported **per bucket**, then overall. A dashboard **mix slider** recomputes blended metrics (Σ wᵢ · metricᵢ) for any traffic mix a judge picks.

### Data splits [AI-RECORDED]
| Split | Size | Use |
|---|---|---|
| Train | ~500 (dataset train splits) | Estimator labels |
| Dev | 100 (20 per bucket) | Thresholds, prompts |
| **Test (locked)** | **300 (60 per bucket)** | **Run once at end of Day 4**; config hash and seed recorded |

### Metrics
- Accuracy per bucket
- Cost per query in $, from token counts × price
- Latency p50 and **p95**
- Escalation rate
- Tier distribution
- Cost-vs-quality curve against the baselines

**Not yet defined [OPEN]:** grading method, the headline number, win/fail criteria, ablations.

### Demo
- A Streamlit UI shows the chosen pathway, each step, its cost and latency, and any escalation for a live query.
- Showcase scenario: financial analysis (e.g. an Alphabet earnings-call comparison), used only for the demo.
- Fallback for live failures: [OPEN] (cached replays proposed).

---

## Appendix A: Research basis (from `RESEARCH.md`)
- **Survey:** Moslem & Kelleher, *Dynamic Model Routing and Cascading for Efficient LLM Inference*, TMLR 2026 (arXiv 2603.04445)
- **Routing:** RouteLLM (LMSYS, arXiv 2406.18665); Bedrock Intelligent Prompt Routing; Microsoft Foundry Model Router; GPT-5 real-time router; vLLM Semantic Router
- **Cascades and confidence:** FrugalGPT, AutoMix (NeurIPS 2024), Cascade Routing (arXiv 2410.10347), Self-REF
- **Planning:** Adaptive-RAG (arXiv 2403.14403), LLMCompiler (ICML 2024), ReWOO (arXiv 2305.18323), HuggingGPT, FlowBank (2026)
- **Conclusion drawn [AI]:** no open system does the full loop (route → plan → confidence → escalate → track). The novelty claim is the *integration*. **[UNVALIDATED]:** this is a literature-scan conclusion, not an exhaustive search.

## Appendix B: Notes for the AI designing the briefing page
- The reader is a senior infrastructure engineer. Skip basic explanations.
- **Above the fold:** section 0 (the 3-minute version), plus the single runtime flow diagram from 3.1.
- **Second screen:** section 9 (the three decisions) and section 7 (critical review). This is where the expert's time should go.
- Make the provenance labels visible as small tags: [USER] / [AI] / [CONFIRMED] / [UNVALIDATED] / [OPEN].
- State clearly that **no code exists yet**.
- Sections 1–6, 8 and 10: collapsible detail.
