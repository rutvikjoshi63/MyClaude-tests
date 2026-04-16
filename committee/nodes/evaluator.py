"""Evaluator node — checks consensus among critics.

Consensus logic:
- Both critics score >= 8, no CRITICAL issues → consensus
- One critic failed, other scores >= 7, no CRITICAL → degraded consensus
- Both critics failed → force synthesis with warning
- Scores < threshold or CRITICAL issues → revise (if iteration < max)
- iteration >= max_iterations → force synthesis with remaining concerns
"""

from __future__ import annotations

from committee.config import THRESHOLDS
from committee.state import CommitteeState, CritiqueResult, Revision


def _has_critical_issues(critique: CritiqueResult) -> bool:
    return any(i.severity == "critical" for i in critique.issues)


def _is_error(critique: CritiqueResult) -> bool:
    return critique.error is not None


def evaluate_node(state: CommitteeState) -> dict:
    """Evaluate critiques and decide whether to revise or synthesize."""
    critiques = state["pending_critiques"]
    iteration = state["current_iteration"]
    max_iter = THRESHOLDS.max_iterations
    threshold = THRESHOLDS.consensus_threshold
    degraded = THRESHOLDS.degraded_threshold

    # Record this iteration in history
    revision = Revision(
        iteration=iteration,
        plan_snapshot=state["current_plan"],
        critiques=tuple(critiques),
    )

    valid = [c for c in critiques if not _is_error(c)]
    errored = [c for c in critiques if _is_error(c)]

    # Both critics failed
    if not valid:
        return {
            "consensus_reached": True,
            "consensus_reason": f"Force synthesis: all critics failed ({len(errored)} errors)",
            "revision_history": [revision],
        }

    has_critical = any(_has_critical_issues(c) for c in valid)
    all_above_threshold = all(c.scores.overall >= threshold for c in valid)
    single_above_degraded = len(valid) == 1 and valid[0].scores.overall >= degraded

    # Full consensus
    if len(valid) >= 2 and all_above_threshold and not has_critical:
        avg_score = sum(c.scores.overall for c in valid) / len(valid)
        return {
            "consensus_reached": True,
            "consensus_reason": f"Consensus reached: avg score {avg_score:.1f}/10, no critical issues",
            "revision_history": [revision],
        }

    # Degraded consensus (one critic failed)
    if single_above_degraded and not has_critical:
        return {
            "consensus_reached": True,
            "consensus_reason": (
                f"Degraded consensus: {valid[0].critic_model} scored "
                f"{valid[0].scores.overall}/10, other critic failed"
            ),
            "revision_history": [revision],
        }

    # Max iterations reached — force synthesis
    if iteration >= max_iter:
        scores_summary = ", ".join(
            f"{c.critic_model}={c.scores.overall}" for c in valid
        )
        return {
            "consensus_reached": True,
            "consensus_reason": (
                f"Force synthesis after {max_iter} iterations. "
                f"Scores: {scores_summary}. "
                f"Critical issues remaining: {has_critical}"
            ),
            "revision_history": [revision],
        }

    # No consensus — needs revision
    scores_summary = ", ".join(
        f"{c.critic_model}={c.scores.overall}" for c in valid
    )
    return {
        "consensus_reached": False,
        "consensus_reason": (
            f"Iteration {iteration}: scores below threshold ({scores_summary})"
            + (", CRITICAL issues present" if has_critical else "")
        ),
        "revision_history": [revision],
    }
