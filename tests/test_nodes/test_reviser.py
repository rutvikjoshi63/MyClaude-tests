"""Tests for the reviser node."""

from committee.models.base import LLMResponse
from committee.nodes.reviser import revise_node
from committee.state import CommitteeState, CritiqueResult, Issue, Scores, _RESET_SENTINEL
from tests.conftest import SAMPLE_PLAN


def _make_state(critiques: list[CritiqueResult]) -> CommitteeState:
    return {
        "user_prompt": "Review auth flow",
        "task_type": "code-review",
        "context_files": [],
        "wiki_cross_refs": [],
        "current_plan": SAMPLE_PLAN,
        "current_iteration": 1,
        "pending_critiques": critiques,
        "revision_history": [],
        "consensus_reached": False,
        "consensus_reason": "",
        "final_output": "",
        "wiki_filename": "",
        "errors": [],
    }


class TestReviseNode:
    def test_produces_revised_plan(self, low_critique, mock_claude_revise):
        state = _make_state([low_critique])
        result = revise_node(state)
        assert "Addendum" in result["current_plan"]
        assert result["current_iteration"] == 2

    def test_resets_critiques(self, low_critique, mock_claude_revise):
        state = _make_state([low_critique])
        result = revise_node(state)
        assert result["pending_critiques"] == _RESET_SENTINEL

    def test_preserves_plan_on_error(self, low_critique, mock_claude_revise):
        mock_claude_revise.return_value = LLMResponse(
            model="claude-opus-4-6",
            content="",
            error="API error",
        )
        state = _make_state([low_critique])
        result = revise_node(state)
        assert result["current_plan"] == SAMPLE_PLAN
        assert result["errors"] == ["API error"]

    def test_includes_critique_in_prompt(self, mock_claude_revise):
        critique = CritiqueResult(
            critic_model="gpt-5.1",
            scores=Scores(overall=5.0),
            issues=(Issue(severity="critical", description="SQL injection risk"),),
        )
        state = _make_state([critique])
        revise_node(state)
        call_args = mock_claude_revise.call_args
        prompt = call_args.kwargs.get("prompt", call_args[1].get("prompt", ""))
        assert "SQL injection" in prompt
