"""State schema for the Committee of LLMs graph.

Defines the TypedDict state contract, dataclasses for structured data,
and custom reducers for fan-in aggregation.
"""

from __future__ import annotations

import operator
from dataclasses import dataclass, field
from typing import Annotated, TypedDict

# ── Sentinel for clearing critiques between iterations ──────────────────────


_RESET_SENTINEL = "__RESET_CRITIQUES__"


# ── Data classes ────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class Issue:
    """A single issue found during critique."""

    severity: str  # "critical" | "major" | "minor" | "suggestion"
    description: str
    suggestion: str = ""


@dataclass(frozen=True)
class Scores:
    """Critique scores on a 1-10 scale."""

    correctness: float = 0.0
    completeness: float = 0.0
    clarity: float = 0.0
    overall: float = 0.0


@dataclass(frozen=True)
class CritiqueResult:
    """Structured output from a single critic model."""

    critic_model: str
    scores: Scores = field(default_factory=Scores)
    issues: tuple[Issue, ...] = ()
    strengths: tuple[str, ...] = ()
    suggestions: tuple[str, ...] = ()
    error: str | None = None


@dataclass(frozen=True)
class Revision:
    """A single revision record in the history."""

    iteration: int
    plan_snapshot: str
    critiques: tuple[CritiqueResult, ...]
    revision_notes: str = ""


# ── Custom reducer ──────────────────────────────────────────────────────────


def critique_reducer(
    existing: list[CritiqueResult],
    new: list[CritiqueResult] | str,
) -> list[CritiqueResult]:
    """Reducer for pending_critiques that supports reset between iterations.

    - If `new` is the reset sentinel string, returns an empty list.
    - Otherwise, appends new critiques to the existing list.
    """
    if new == _RESET_SENTINEL:
        return []
    if isinstance(new, list):
        return [*existing, *new]
    return existing


# ── Graph state ─────────────────────────────────────────────────────────────


class CommitteeState(TypedDict):
    """Full state flowing through the LangGraph committee graph."""

    # Input
    user_prompt: str
    task_type: str  # "code-review" | "architecture-plan" | "implementation-plan"
    context_files: list[str]
    wiki_cross_refs: list[str]

    # Current iteration
    current_plan: str
    current_iteration: int

    # Parallel fan-in (critics append independently; reset between rounds)
    pending_critiques: Annotated[list[CritiqueResult], critique_reducer]

    # History (append-only across the entire run)
    revision_history: Annotated[list[Revision], operator.add]

    # Consensus
    consensus_reached: bool
    consensus_reason: str

    # Output
    final_output: str
    wiki_filename: str
    errors: Annotated[list[str], operator.add]
