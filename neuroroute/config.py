"""All knobs in one place. Values marked VERIFY are unvalidated assumptions."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# --- Run mode ---------------------------------------------------------------
# mock = fake model calls with realistic latency (no AWS needed)
# live = real Bedrock calls
MODE = os.getenv("NEUROROUTE_MODE", "mock")
AWS_PROFILE = os.getenv("NEUROROUTE_AWS_PROFILE", os.getenv("AWS_PROFILE", "reportgen"))
AWS_REGION = os.getenv("NEUROROUTE_AWS_REGION", "ap-southeast-2")

# --- Model ladder (VERIFY: IDs / inference-profile prefixes per region via scripts/check_bedrock.py)
MODELS = {
    "small": "amazon.nova-micro-v1:0",
    "medium": "amazon.nova-lite-v1:0",
    "large": "au.anthropic.claude-sonnet-4-6",
}

# USD per 1M tokens (input, output). VERIFY against the Bedrock pricing page for your region.
PRICES = {
    "amazon.nova-micro-v1:0": (0.035, 0.14),
    "amazon.nova-lite-v1:0": (0.06, 0.24),
    "au.anthropic.claude-sonnet-4-6": (3.00, 15.00),
}

# Mock-mode latency per call in seconds (roughly the problem statement's example)
MOCK_LATENCY_S = {"small": 0.12, "medium": 0.45, "large": 1.5, "retrieve": 0.08, "calculator": 0.001}

# --- Policy -----------------------------------------------------------------
ESCALATION = {"A": "B1", "B1": "C", "B2": "C", "C": None}   # one tier up at a time
MAX_ESCALATIONS = 2
MAX_CONCURRENCY = 4
MAX_TOKENS = 1024

# Self-consistency on tier A (experiments/confidence: chosen on dev, confirmed once on test).
# Extra Nova Micro samples run in parallel with the answer; pass when >= SC_MIN_AGREE of them agree with it.
SC_SAMPLES = 3
SC_TEMPERATURE = 0.7
SC_MIN_AGREE = 2

# Testing hook: force the confidence check to fail on these tiers, e.g. "A,B1"
FORCE_FAIL_TIERS = {t for t in os.getenv("NEUROROUTE_FORCE_FAIL", "").split(",") if t}

# --- Storage ----------------------------------------------------------------
DATA_DIR = ROOT / "data"
DB_PATH = DATA_DIR / "traces.sqlite"
CACHE_DIR = DATA_DIR / "llm_cache"

# --- Retrieval ----------------------------------------------------------------
DOCS_DIR = DATA_DIR / "docs"
INDEX_DIR = DATA_DIR / "index"
EMBED_MODEL = "amazon.titan-embed-text-v2:0"
EMBED_DIM = 512
EMBED_PRICE_PER_M = 0.02     # USD per 1M input tokens (VERIFY)
CHUNK_CHARS = 1200
CHUNK_OVERLAP = 200
TOP_K = 4
# Retrieval is used only when the query actually matches the indexed documents (max cosine similarity).
# Measured on dev: questions about the filings 0.53-0.77, everything else 0.12-0.25.
RETRIEVAL_MIN_SIM = 0.40

# --- Budget policy ---------------------------------------------------------------
# Max total spend per query (USD), by how demanding the query looks. Tuned by feedback, see brain/policy.py.
BUDGET_USD = {"easy": 0.015, "medium": 0.02, "hard": 0.03}
# Fallback cost estimate of one attempt per tier, used until the trace store has history (USD).
EST_TIER_COST = {"A": 0.00002, "B1": 0.0002, "B2": 0.00005, "C": 0.01}
MIN_RUNS_FOR_POLICY = 5          # trace-store evidence needed before the feedback loop changes anything
SKIP_TIER_BELOW = 0.4            # first-attempt pass rate under this → start one tier higher for that bucket
