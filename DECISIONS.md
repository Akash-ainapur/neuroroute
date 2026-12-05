# NeuroRoute — Design Decisions (Grill Round 1)

## D1. Baselines — no strawman
| Baseline | What | Why |
|---|---|---|
| **Always-Small** | Nova Micro, every query | Quality floor |
| **Always-Large** | Claude Sonnet, every query | Honest production default |
| **Always-Large+RAG** | Sonnet + retrieval on every query | **Strongest fair fixed pipeline → headline comparison** |
| **Bedrock IPR** | AWS Intelligent Prompt Routing | Industry router (cut if behind) |

Headline claim is always vs **Always-Large+RAG**. Opus not used (strawman + cost).

## D2. Workload mix — can't be gamed
- 5 buckets, **equal size**: Easy facts · Math reasoning (GSM8K) · Hard knowledge (MMLU) · Multi-hop retrieval (HotpotQA) · High-risk (custom, gold answers)
- Report **per bucket** (primary) + overall.
- Blended cost/accuracy = Σ wᵢ · metricᵢ → dashboard **mix slider**: judge sets their own traffic mix, numbers recompute live.

## D3. Estimator latency — never slower than the easy path
1. **Stage 0 — rules (<1 ms):** modality by file type, regex for live-data words (now/today/latest/price), math, risk keywords, length.
2. **Stage 1 — local classifier (~10 ms):** local sentence-embedding model + kNN/logistic regression. No network call.
3. **Stage 2 — Nova Micro JSON flags:** only when Stage 1 is unsure (low margin).
4. **Speculative execution:** start the Tier-A Nova Micro answer **in parallel** with the estimator. If tier = A, the answer is already in flight → ~0 added latency. Wasted call on non-A queries costs ~nothing.

**Labels (Adaptive-RAG method):** on a separate training pool (~500 Qs from dataset *train* splits), run cheapest solver first; label = cheapest tier that answers correctly; ties → simpler.

## D4. Escalation economics — do the math first
Expected cost per query: `E[cost] = c_tier · (1 + k_checks) + p_escalate · c_next_tier`

Approx Bedrock ratio Sonnet : Nova Micro ≈ 100 : 1 (verify on pricing page).
- Tier A with 3× self-consistency ≈ 3% of a Sonnet call.
- Even at **40% escalation**: 0.03 + 0.40 × 1.0 = **0.43 of Always-Large** → still 57% cheaper.
- Break-even escalation rate ≈ 97% → **cost is not the risk. Latency (p95) and missed errors are.**

Rules:
- Self-consistency samples run **in parallel** (latency ≈ 1 call); 2 samples first, 3rd only if they disagree.
- Max 2 escalations; report **p95 latency**, not just average.

## D5. No tuning on the test set
| Split | Size | Used for |
|---|---|---|
| Train pool | ~500 (dataset train splits) | Estimator labels/classifier — Nova Micro calls only, cheap |
| Dev | 100 (20/bucket) | Thresholds, escalation limits, prompts |
| **Test (locked)** | 300 (60/bucket) | Run **once** at end of Day 4 |

Freeze config (hash it) before the test run; fixed random seed; log both in README.

## D6. Bedrock quotas & budget — check Day 1, not Day 4
- `check_bedrock.py`: pings Nova Micro / Nova Lite / Haiku / Sonnet + Titan embeddings in **one region**, prints latency + errors.
- Check **Service Quotas** (requests/tokens per minute per model) → request increases **Day 1** (approval can take days). Use **cross-region inference profiles** for higher throughput.
- **Disk cache every LLM call** (key = hash(model, prompt, params)) → re-runs cost $0.
- asyncio semaphore concurrency limit + exponential backoff on throttling.
- Est. full benchmark spend: well under ~$50 → set an **AWS Budget alert at $50**.
