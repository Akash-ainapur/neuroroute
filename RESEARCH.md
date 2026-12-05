# NeuroRoute — Research Notes

## Step 1: Surveys (map of the field)

**Master survey:** *Dynamic Model Routing and Cascading for Efficient LLM Inference: A Survey* — Moslem & Kelleher, TMLR 2026
- Paper: https://arxiv.org/abs/2603.04445
- Curated list (all papers + code): https://github.com/ymoslem/awesome-llm-routing-cascading

**Two core ideas from it:**
- **Routing** = decide *before* running (look at query → pick model). Cheap, fast, but commits blind.
- **Cascading** = run small model first → check quality → escalate if bad. Sees the answer, but may pay twice.
- NeuroRoute = **both** (estimator routes first, confidence check cascades after).

**Key papers it points to (shortlist for Step 2):**

| Paper | Why it matters for us |
|---|---|
| FrugalGPT (Chen, Zaharia, Zou) | Original "cheap model first + quality scorer" cascade |
| AutoMix (NeurIPS 2024) | Small model self-verifies → escalates on low confidence (our confidence check) |
| Cascade Routing (Dekoninck et al., arXiv 2410.10347) | Unifies routing + cascading; says **quality estimation is the critical piece** |
| CRE-Router (Moslem et al. 2026) | Cluster → route → escalate pipeline; cost metric choice matters |
| BEST-Route (Microsoft, ICML 2025) | Routing + how much test-time compute to spend (our budget) |
| RouterBench (ICML 2024 workshop) | Benchmark for comparing routers (our "beat fixed pipeline" proof) |
| Self-REF / Confidence tokens (ICML 2025) | Model emits its own confidence score |

## Step 2: How frontier players do LLM routing

| Player | What they ship | How it decides |
|---|---|---|
| **OpenAI** — GPT-5 | Fast model + thinking model + **real-time router** | Lightweight classifier on conversation type, complexity, tool needs, explicit intent ("think hard") |
| **Microsoft** — Foundry Model Router | `model="auto"`, routes across 40+ models | Router trained on billions of interactions **predicts how well each model would answer**, then picks by mode: quality / cost / balanced |
| **AWS** — Bedrock Intelligent Prompt Routing | One endpoint, 2 models in same family + fallback | **Predicts response quality per model**; uses cheap one unless quality gap > threshold (`responseQualityDifference`) |
| **Google / Anthropic** — adaptive thinking | Single model, variable thinking budget | Model decides how much to reason (Gemini dynamic thinking, Claude adaptive effort). Google blog also shows **cheap classifiers routing across models + thinking levels** |
| **LMSYS** — RouteLLM (open source) | Strong vs weak model router | Trained on Chatbot Arena **human preference data** (matrix factorization / BERT classifier). 85% cost cut on MT Bench at 95% GPT-4 quality; router overhead < 0.4% |

**The pattern they all follow:**
1. **Router = small, cheap classifier** (never a big LLM) — overhead must be tiny.
2. **Predict quality, not "difficulty"** — the router answers "will the cheap model's answer be good enough?"
3. **One knob** for the trade-off (cost threshold / routing mode / quality gap).
4. **Two axes of routing:** *which model* AND *how much thinking* (compute budget).
5. **Traceability** — every response says which model served it (our cost/latency tracker).
6. **Proof = cost-vs-quality curve** against "always use the big model".

**Takeaway for NeuroRoute:** copy the RouteLLM recipe (open, trainable, has eval code) for the router, add the AWS-style quality threshold + fallback for escalation, and show the cost-quality curve like RouteLLM does.

## Step 3: RouteLLM deep dive (our base recipe)

Repo: https://github.com/lm-sys/routellm · Paper: https://arxiv.org/abs/2406.18665 · Apache-2.0 · 5.7k stars · **last commit Aug 2024 (unmaintained)**

**Core idea (one line):** For each prompt, predict *"probability the strong model's answer beats the weak model's"*. If > threshold → strong model, else → weak model.

**The whole router is one function:** `calculate_strong_win_rate(prompt) -> float`

**4 routers included:**
| Router | How | Notes |
|---|---|---|
| `mf` (matrix factorization) | Learns prompt embedding × model scores from preference votes | **Recommended** — strong + lightweight |
| `sw_ranking` | Weighted Elo, votes weighted by similarity to prompt | No training needed |
| `bert` | BERT classifier on preference data | Classic small classifier |
| `causal_llm` | Fine-tuned LLM classifier | Heaviest |
| `random` | Coin flip | **Baseline** |

**Training data:** Chatbot Arena human votes (55k) + augmented with GPT-4-as-judge labels. All on HuggingFace (`routellm`, `lmsys`).

**Knob:** cost threshold, calibrated as "I want X% of queries to hit the strong model" (`calibrate_threshold --strong-model-pct 0.5`).

**Eval built in:** `routellm.evals.evaluate` on MMLU, GSM8K, MT-Bench → prints results + **cost-vs-quality plot**, compared against `random`.

**Plumbing:** OpenAI-compatible client/server, uses LiteLLM → any provider or local Ollama models. Routers generalize to other model pairs without retraining. ⚠ `mf`/`sw_ranking` need an OpenAI key for embeddings.

### What RouteLLM gives NeuroRoute vs what we must add

| PS requirement | RouteLLM | We add |
|---|---|---|
| Complexity estimator | ✅ win-rate predictor (`mf`) | Extra flags: needs retrieval / tool / vision / high-risk |
| Dynamic routing | ⚠ only 2 models | **3+ tiers** (small → medium+RAG → large+verify) |
| Graph generation | ❌ | Router picks a *pipeline*, not just a model |
| Confidence check | ❌ (decides before running) | Post-answer confidence (self-verify / agreement / logprobs) |
| Automatic escalation | ❌ | Cascade: low confidence → next tier |
| Cost/latency tracking | ⚠ cost proxy only | Per-query ms + $ + tokens logger |
| Beat fixed pipeline | ✅ eval + plots | Reuse; add "always-large" baseline |

**Plan:** use RouteLLM's `mf` router as the **pre-run estimator**, wrap it in our own **tiered cascade** (AutoMix-style self-verify for confidence), and reuse its **eval harness + plots** for the proof.

## Step 4: Model/Tool Graph Generation (the planner)

| Reference | What it does | Steal this |
|---|---|---|
| **Adaptive-RAG** (NAACL 2024, arXiv 2403.14403) | Small classifier picks A = no retrieval / B = single-step RAG / C = multi-step | **The "skip the planner" gate.** Labels made by running simplest solver first; ties → simpler. ⚠ classifier only ~54% accurate → needs confidence check behind it |
| **LLMCompiler** (ICML 2024, github.com/SqueezeAILab/LLMCompiler) | Planner outputs a **DAG of tasks** with `$1, $2` placeholders → Task Fetching Unit runs independent tasks **in parallel**, fills placeholders → Joiner answers or **replans** | **The graph format + parallel executor.** Fetching unit is plain code, no LLM. Streams tasks as planned |
| **ReWOO** (arXiv 2305.18323) | Planner → Workers → Solver. Plan once with placeholders, only 2 LLM calls | **Cheapest planning** (~5x fewer tokens than ReAct). Breaks if a tool returns junk → fall back to replan |
| **HuggingGPT** (arXiv 2303.17580) | LLM controller: task planning → **model selection** → execution → response, across vision/audio models | **Multimodal model selection** inside the graph |
| ReAct / Plan-and-Execute (LangGraph templates) | Think → act → observe loop / plan then execute with replan | Fallback when static plan fails |

**Recipe for NeuroRoute planner:**
1. **Gate** (Adaptive-RAG style, part of estimator): tier A/B → fixed recipe, no planner. Only tier C calls planner.
2. **Plan** (LLMCompiler/ReWOO format): planner LLM emits JSON DAG over a fixed menu of nodes: `small_llm, medium_llm, large_llm, retrieve, web_search, calculator, vision, asr, verifier`.
3. **Execute** in parallel where no dependencies; fill `$n` placeholders.
4. **Join:** answer, or replan if a node failed (max 1–2 replans = budget).

Example (Alphabet query):
```
$1 = retrieve("Alphabet Q2 earnings call")       # parallel
$2 = retrieve("Alphabet Q3 earnings call")       # parallel
$3 = large_llm("compare + predict next bet", $1, $2)
$4 = verifier($3, sources=[$1,$2])
```

## Step 5: Has anyone built the whole thing?

**Short answer: pieces yes, the full loop (route + plan + confidence + escalate + track) as one open system — no clear winner.**

| System | Route model | Decide RAG/tools | Plan graph | Confidence + escalate | Open? |
|---|---|---|---|---|---|
| RouteLLM (LMSYS) | ✅ 2 models | ❌ | ❌ | ❌ | ✅ |
| vLLM Semantic Router (Red Hat, arXiv 2510.08731) | ✅ intent classifier | ⚠ reasoning on/off | ❌ | ❌ | ✅ — production-grade (Envoy) |
| Not Diamond | ✅ N models, trainable on your data | ❌ | ❌ | ❌ | ❌ commercial |
| MS Foundry / AWS Bedrock routers | ✅ | ❌ | ❌ | ⚠ AWS fallback | ❌ |
| AutoMix / FrugalGPT | ⚠ | ❌ | ❌ | ✅ cascade | ✅ research code |
| Adaptive-RAG | ❌ | ✅ none/single/multi | ❌ | ❌ | ✅ |
| LLMCompiler / ReWOO | ❌ | ✅ | ✅ | ⚠ replan | ✅ |
| **FlowBank** (2026, Yuan et al.) | ❌ | ✅ | ✅ **precomputed workflow portfolio, match query → workflow by perf/cost** | ❌ | research |

**FlowBank = closest to our "templates A/B + planner only for C" idea** — validates precompute-and-reuse over planning every query.

**NeuroRoute's novelty = the integration:** one loop where the estimator picks a tier, templates/planner build the graph, confidence check escalates, and every step is cost-tracked — benchmarked vs always-large.

Sources: openai.com/index/introducing-gpt-5 · learn.microsoft.com/azure/foundry/openai/concepts/model-router · docs.aws.amazon.com/bedrock/latest/userguide/prompt-routing.html · lmsys.org/blog/2024-07-01-routellm · github.com/lm-sys/routellm · developers.googleblog.com (cost-per-task cheap classifiers)
