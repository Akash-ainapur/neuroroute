"""Budget policy + the simple feedback loop.

Budget: cap on total spend per query, chosen from the query's difficulty (config.BUDGET_USD).
Feedback: per bucket (difficulty, retrieval, tool, risk) the trace store records how often each tier passed.
If a bucket's first-attempt tier keeps failing, new queries in that bucket start one tier higher; the
expected cost of the next attempt comes from observed history instead of the constant fallback.
Mode-aware: mock runs never influence live decisions.
"""
from __future__ import annotations

from dataclasses import replace

from neuroroute import config
from neuroroute.contracts import Flags, Route
from neuroroute.storage import trace_store


def bucket(f: Flags) -> str:
    return f"{f.difficulty}|ret={int(f.needs_retrieval)}|tool={int(f.needs_tool)}|risk={f.risk}"


def budget_for(f: Flags) -> float:
    return config.BUDGET_USD["hard" if f.risk == "high" else f.difficulty]


def expected_cost(tier: str) -> float:
    observed = trace_store.mean_cost(tier, config.MODE)
    return observed if observed is not None else config.EST_TIER_COST[tier]


def adjust(route: Route) -> Route:
    """Feedback: skip a tier that has been failing for this kind of query."""
    stats = trace_store.verified_first_attempt_stats(bucket(route.flags), route.tier, config.MODE)
    if stats and stats[0] >= config.MIN_RUNS_FOR_POLICY and stats[1] / stats[0] < config.SKIP_TIER_BELOW:
        nxt = {"A": "C", "B1": "C", "B2": "C", "C": None}[route.tier]
        if nxt:
            return replace(route, tier=nxt, source="policy",
                           reason=f"{route.reason}; policy: tier {route.tier} passed {stats[1]}/{stats[0]} here")
    return route


def can_afford(spent: float, next_tier: str, budget: float) -> bool:
    return spent + expected_cost(next_tier) <= budget
