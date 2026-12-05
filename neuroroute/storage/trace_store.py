"""SQLite trace store. Every attempt and every step is saved, including failed ones,
so the true cost of escalation shows up in the numbers."""
from __future__ import annotations

import json
import sqlite3
from dataclasses import asdict

from neuroroute import config
from neuroroute.contracts import Trace

_SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
  query_id TEXT PRIMARY KEY, started_at REAL, mode TEXT, query TEXT,
  first_tier TEXT, final_tier TEXT, escalations INTEGER, passed INTEGER,
  total_cost_usd REAL, total_latency_ms REAL, estimator_ms REAL, final_answer TEXT, trace_json TEXT
);
CREATE TABLE IF NOT EXISTS steps (
  query_id TEXT, attempt INTEGER, tier TEXT, step_id TEXT, op TEXT, model TEXT,
  input_tokens INTEGER, output_tokens INTEGER, cost_usd REAL, latency_ms REAL,
  cached INTEGER, error TEXT, confidence_passed INTEGER
);
CREATE TABLE IF NOT EXISTS attempt_stats (
  query_id TEXT, attempt INTEGER, bucket TEXT, tier TEXT, passed INTEGER,
  cost_usd REAL, latency_ms REAL, mode TEXT
);
CREATE TABLE IF NOT EXISTS gold_feedback (
  query_id TEXT PRIMARY KEY, correct INTEGER NOT NULL
);
"""


def _connect() -> sqlite3.Connection:
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(config.DB_PATH)
    con.executescript(_SCHEMA)
    return con


def save(trace: Trace) -> None:
    con = _connect()
    with con:
        con.execute(
            "INSERT OR REPLACE INTO runs VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (trace.query.id, trace.started_at, trace.mode, trace.query.text,
             trace.attempts[0].graph.tier, trace.final_tier, len(trace.attempts) - 1,
             int(trace.attempts[-1].confidence.passed), trace.total_cost_usd, trace.total_latency_ms,
             trace.estimator_ms, trace.final_answer, json.dumps(asdict(trace), default=str)),
        )
        for i, a in enumerate(trace.attempts):
            for r in a.results:
                con.execute(
                    "INSERT INTO steps VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (trace.query.id, i, a.graph.tier, r.step_id, r.op, r.model, r.input_tokens,
                     r.output_tokens, r.cost_usd, r.latency_ms, int(r.cached), r.error, int(a.confidence.passed)),
                )
        from neuroroute.brain import policy
        for i, a in enumerate(trace.attempts):
            con.execute("INSERT INTO attempt_stats VALUES (?,?,?,?,?,?,?,?)",
                        (trace.query.id, i, policy.bucket(a.route.flags), a.graph.tier,
                         int(a.confidence.passed), a.cost_usd, a.latency_ms, trace.mode))
    con.close()


def first_attempt_stats(bucket: str, tier: str, mode: str):
    """(runs, passes) for first attempts in this bucket that started at this tier, or None."""
    con = _connect()
    row = con.execute("SELECT COUNT(*), COALESCE(SUM(passed),0) FROM attempt_stats "
                      "WHERE bucket=? AND tier=? AND attempt=0 AND mode=?", (bucket, tier, mode)).fetchone()
    con.close()
    return row if row and row[0] else None


def record_feedback(query_id: str, correct: bool) -> None:
    """Record externally checked correctness for a saved run. A verifier verdict is not accepted here."""
    con = _connect()
    if not con.execute("SELECT 1 FROM runs WHERE query_id=?", (query_id,)).fetchone():
        con.close()
        raise ValueError("query_id has no saved run")
    with con:
        con.execute("INSERT OR REPLACE INTO gold_feedback VALUES (?,?)", (query_id, int(correct)))
    con.close()


def verified_first_attempt_stats(bucket: str, tier: str, mode: str):
    """Count only externally labelled runs whose first attempt was final (no escalation)."""
    con = _connect()
    row = con.execute(
        "SELECT COUNT(*), COALESCE(SUM(f.correct),0) FROM attempt_stats a "
        "JOIN gold_feedback f ON f.query_id=a.query_id "
        "JOIN runs r ON r.query_id=a.query_id "
        "WHERE a.bucket=? AND a.tier=? AND a.attempt=0 AND a.mode=? AND r.escalations=0",
        (bucket, tier, mode),
    ).fetchone()
    con.close()
    return row if row and row[0] else None


def mean_cost(tier: str, mode: str):
    con = _connect()
    row = con.execute("SELECT AVG(cost_usd), COUNT(*) FROM attempt_stats WHERE tier=? AND mode=?",
                      (tier, mode)).fetchone()
    con.close()
    return row[0] if row and row[1] >= config.MIN_RUNS_FOR_POLICY else None


def recent(limit: int = 10) -> list[tuple]:
    con = _connect()
    rows = con.execute(
        "SELECT query_id, mode, first_tier, final_tier, escalations, passed, "
        "ROUND(total_cost_usd, 6), ROUND(total_latency_ms), substr(query, 1, 50) "
        "FROM runs ORDER BY started_at DESC LIMIT ?", (limit,)).fetchall()
    con.close()
    return rows
