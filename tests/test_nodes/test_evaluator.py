"""Tests for the evaluator node — consensus logic."""

from committee.nodes.evaluator import evaluate_node
from committee.state import CommitteeState, CritiqueResult, Issue, Scores
from tests.conftest import SAMPLE_PLAN


def _make_state(
    critiques: list[CritiqueResult],
    iteration: int = 1,
) -> CommitteeState:
    return {
        "user_prompt": "Review auth flow",
        "task_type": "code-review",
        "context_files": [],
        "wiki_cross_refs": [],
        "current_plan": SAMPLE_PLAN,
        "current_iteration": iteration,
        "pending_critiques": critiques,
        "revision_history": [],
        "consensus_reached": False,
        "consensus_reason": "",
        "final_output": "",
        "wiki_filename": "",
        "errors": [],
    }


class TestFullConsensus:
    def test_both_above_threshold(self, good_critique):
        other = CritiqueResult(
            critic_model="gpt-5.1",
            scores=Scores(correctness=9.0, completeness=8.5, clarity=9.0, overall=9.0),
        )
        state = _make_state([good_critique, other])
        result = evaluate_node(state)
        assert result["consensus_reached"] is True
        assert "Consensus reached" in result["consensus_reason"]

    def test_both_at_exactly_threshold(self):
        c1 = CritiqueResult(critic_model="a", scores=Scores(overall=8.0))
        c2 = CritiqueResult(critic_model="b", scores=Scores(overall=8.0))
        state = _make_state([c1, c2])
        result = evaluate_node(state)
        assert result["consensus_reached"] is True


class TestDegradedConsensus:
    def test_one_error_other_above_degraded(self, good_critique, error_critique):
        state = _make_state([good_critique, error_critique])
        result = evaluate_node(state)
        assert result["consensus_reached"] is True
        assert "Degraded" in result["consensus_reason"]

    def test_one_error_other_below_degraded(self, error_critique):
        low = CritiqueResult(
            critic_model="gemini-3.1-pro",
            scores=Scores(overall=5.0),
        )
        state = _make_state([low, error_critique])
        result = evaluate_node(state)
        # Below threshold, should not reach consensus (needs revision or max iter)
        assert result["consensus_reached"] is False


class TestNoConsensus:
    def test_scores_below_threshold(self, low_critique):
        other = CritiqueResult(
            critic_model="gemini-3.1-pro",
            scores=Scores(overall=6.0),
        )
        state = _make_state([low_critique, other])
        result = evaluate_node(state)
        assert result["consensus_reached"] is False
        assert "below threshold" in result["consensus_reason"]

    def test_critical_issues_block_consensus(self):
        c1 = CritiqueResult(
            critic_model="a",
            scores=Scores(overall=9.0),
            issues=(Issue(severity="critical", description="SQL injection"),),
        )
        c2 = CritiqueResult(critic_model="b", scores=Scores(overall=9.0))
        state = _make_state([c1, c2])
        result = evaluate_node(state)
        assert result["consensus_reached"] is False
        assert "CRITICAL" in result["consensus_reason"]


class TestForceSynthesis:
    def test_both_critics_failed(self, error_critique):
        other_error = CritiqueResult(
            critic_model="gemini-3.1-pro",
            error="Gemini API error: timeout",
        )
        state = _make_state([error_critique, other_error])
        result = evaluate_node(state)
        assert result["consensus_reached"] is True
        assert "all critics failed" in result["consensus_reason"]

    def test_max_iterations_forces_synthesis(self, low_critique):
        other = CritiqueResult(
            critic_model="gemini-3.1-pro",
            scores=Scores(overall=6.0),
        )
        state = _make_state([low_critique, other], iteration=3)
        result = evaluate_node(state)
        assert result["consensus_reached"] is True
        assert "Force synthesis after 3" in result["consensus_reason"]


class TestRevisionHistory:
    def test_records_revision(self, good_critique):
        other = CritiqueResult(critic_model="b", scores=Scores(overall=9.0))
        state = _make_state([good_critique, other])
        result = evaluate_node(state)
        assert len(result["revision_history"]) == 1
        rev = result["revision_history"][0]
        assert rev.iteration == 1
        assert rev.plan_snapshot == SAMPLE_PLAN
        assert len(rev.critiques) == 2
