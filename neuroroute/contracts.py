"""Frozen data shapes. Every module takes these in and hands these back.

Change this file deliberately: every other module depends on it.
"""
from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Literal

Tier = Literal["A", "B1", "B2", "C"]


@dataclass
class Query:
    text: str
    attachments: list[str] = field(default_factory=list)  # file paths (image/audio) — later
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])


@dataclass
class Flags:
    difficulty: Literal["easy", "medium", "hard"] = "easy"
    needs_retrieval: bool = False
    needs_tool: bool = False
    modality: Literal["text", "image", "audio"] = "text"
    risk: Literal["low", "high"] = "low"


@dataclass
class Route:
    tier: Tier
    flags: Flags
    source: str  # which estimator stage decided: "rules" | "classifier" | "llm"
    reason: str = ""
    contract: str = "general"  # general | arithmetic | document | choice | multistep


@dataclass
class Step:
    id: str                      # "1", "2", ... ; referenced as $1, $2 in args
    op: Literal["llm", "retrieve", "calculator", "verify", "evidence_calc", "render"]
    role: str | None = None      # model role for llm/verify: "small" | "medium" | "large"
    args: dict[str, Any] = field(default_factory=dict)
    deps: list[str] = field(default_factory=list)


@dataclass
class Graph:
    tier: Tier
    steps: list[Step]
    answer_step: str             # id of the step whose output is the answer
    source: str = "template"     # "template" | "planner"


@dataclass
class StepResult:
    step_id: str
    op: str
    output: str
    model: str | None = None
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0
    latency_ms: float = 0.0
    cached: bool = False
    error: str | None = None


@dataclass
class Confidence:
    passed: bool
    score: float                 # 0..1
    checks: dict[str, bool] = field(default_factory=dict)
    reason: str = ""


@dataclass
class Attempt:
    route: Route
    graph: Graph
    results: list[StepResult]
    confidence: Confidence
    answer: str
    cost_usd: float
    latency_ms: float
    decisions: dict[str, Any] = field(default_factory=dict)   # the five per-query decisions, see brain/decisions.py


@dataclass
class Trace:
    query: Query
    attempts: list[Attempt] = field(default_factory=list)
    final_answer: str = ""
    final_tier: str = ""
    total_cost_usd: float = 0.0
    total_latency_ms: float = 0.0
    estimator_ms: float = 0.0
    mode: str = "mock"
    budget_usd: float = 0.0
    stop_reason: str = ""        # confident | top_tier | budget | max_escalations
    planning_cost_usd: float = 0.0
    started_at: float = field(default_factory=time.time)
