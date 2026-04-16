"""Shared test fixtures and mock LLM responses."""

from __future__ import annotations

import json
from unittest.mock import patch

import pytest

from committee.models.base import LLMResponse
from committee.state import (
    CommitteeState,
    CritiqueResult,
    Issue,
    Revision,
    Scores,
)


# ── Sample data ─────────────────────────────────────────────────────────────


SAMPLE_PLAN = """\
# Authentication Flow Review

## Executive Summary
The auth flow uses JWT tokens with refresh rotation.

## Current State Analysis
- JWT issued on login, stored in httpOnly cookie
- Refresh tokens stored in database

## Proposed Changes
1. Add token revocation endpoint
2. Implement rate limiting on login
3. Add audit logging for auth events

## Risk Assessment
- Token revocation requires cache invalidation
- Rate limiting may affect legitimate users

## Implementation Order
1. Audit logging (no dependencies)
2. Rate limiting (standalone)
3. Token revocation (depends on cache layer)

## Success Criteria
- All auth events logged
- Login rate limited to 5/min per IP
- Tokens revocable within 1 second
"""


def make_critique_json(
    overall: float = 8.5,
    issues: list[dict] | None = None,
    strengths: list[str] | None = None,
) -> str:
    """Build a valid critique JSON string."""
    return json.dumps({
        "scores": {
            "correctness": overall,
            "completeness": overall - 0.5,
            "clarity": overall,
            "overall": overall,
        },
        "issues": issues or [],
        "strengths": strengths or ["Good structure", "Clear implementation order"],
        "suggestions": ["Consider edge cases"],
    })


GOOD_CRITIQUE_JSON = make_critique_json(overall=8.5)
LOW_CRITIQUE_JSON = make_critique_json(
    overall=5.0,
    issues=[{
        "severity": "critical",
        "description": "Missing CSRF protection",
        "suggestion": "Add CSRF tokens to all state-changing endpoints",
    }],
)


# ── Fixtures ────────────────────────────────────────────────────────────────


@pytest.fixture
def sample_state() -> CommitteeState:
    """Minimal valid CommitteeState for testing."""
    return {
        "user_prompt": "Review the authentication flow",
        "task_type": "code-review",
        "context_files": [],
        "wiki_cross_refs": [],
        "current_plan": "",
        "current_iteration": 0,
        "pending_critiques": [],
        "revision_history": [],
        "consensus_reached": False,
        "consensus_reason": "",
        "final_output": "",
        "wiki_filename": "",
        "errors": [],
    }


@pytest.fixture
def state_with_plan(sample_state: CommitteeState) -> CommitteeState:
    """State after the plan node has run."""
    return {**sample_state, "current_plan": SAMPLE_PLAN, "current_iteration": 1}


@pytest.fixture
def good_critique() -> CritiqueResult:
    return CritiqueResult(
        critic_model="gemini-3.1-pro",
        scores=Scores(correctness=8.5, completeness=8.0, clarity=8.5, overall=8.5),
        issues=(),
        strengths=("Good structure", "Clear implementation order"),
        suggestions=("Consider edge cases",),
    )


@pytest.fixture
def low_critique() -> CritiqueResult:
    return CritiqueResult(
        critic_model="gpt-5.1",
        scores=Scores(correctness=5.0, completeness=4.5, clarity=5.0, overall=5.0),
        issues=(
            Issue(
                severity="critical",
                description="Missing CSRF protection",
                suggestion="Add CSRF tokens to all state-changing endpoints",
            ),
        ),
        strengths=(),
        suggestions=(),
    )


@pytest.fixture
def error_critique() -> CritiqueResult:
    return CritiqueResult(
        critic_model="gpt-5.1",
        error="OpenAI API error: timeout",
    )


@pytest.fixture
def mock_claude_success():
    """Patch call_claude to return a successful plan."""
    with patch("committee.nodes.planner.call_claude") as mock:
        mock.return_value = LLMResponse(
            model="claude-opus-4-6",
            content=SAMPLE_PLAN,
            input_tokens=500,
            output_tokens=800,
            latency_ms=3200.0,
        )
        yield mock


@pytest.fixture
def mock_claude_revise():
    """Patch call_claude in the reviser to return a revised plan."""
    with patch("committee.nodes.reviser.call_claude") as mock:
        mock.return_value = LLMResponse(
            model="claude-opus-4-6",
            content=SAMPLE_PLAN + "\n## Addendum\nCSRF protection added.",
            input_tokens=800,
            output_tokens=900,
            latency_ms=4000.0,
        )
        yield mock


@pytest.fixture
def mock_claude_synthesize():
    """Patch call_claude in the synthesizer to return wiki output."""
    with patch("committee.nodes.synthesizer.call_claude") as mock:
        mock.return_value = LLMResponse(
            model="claude-opus-4-6",
            content="# Authentication Flow Analysis\n\n## Scope\nReview of auth patterns.",
            input_tokens=1000,
            output_tokens=600,
            latency_ms=2500.0,
        )
        yield mock


@pytest.fixture
def wiki_dir(tmp_path):
    """Create a temporary wiki directory with index.md and log.md."""
    wiki = tmp_path / "wiki"
    wiki.mkdir()
    analyses = wiki / "analyses"
    analyses.mkdir()

    index_content = """\
# Wiki Index

> Auto-maintained by Claude. Last updated: 2026-04-12

## Analyses (0)

_No analysis pages yet. Ask Claude to compare or synthesize topics._

## Tags

- `deep-learning` (2 pages)
"""
    (wiki / "index.md").write_text(index_content)

    log_content = """\
# Operation Log

| Time | Operation | Page | Details | Notes |
|------|-----------|------|---------|-------|
"""
    (wiki / "log.md").write_text(log_content)

    return wiki
