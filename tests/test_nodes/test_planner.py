"""Tests for the planner node."""

from committee.nodes.planner import plan_node
from committee.state import CommitteeState
from tests.conftest import SAMPLE_PLAN


class TestPlanNode:
    def test_generates_plan(self, sample_state: CommitteeState, mock_claude_success):
        result = plan_node(sample_state)
        assert result["current_plan"] == SAMPLE_PLAN
        assert result["current_iteration"] == 1
        assert "errors" not in result

    def test_records_error_on_failure(self, sample_state: CommitteeState, mock_claude_success):
        from committee.models.base import LLMResponse

        mock_claude_success.return_value = LLMResponse(
            model="claude-opus-4-6",
            content="",
            error="API timeout",
        )
        result = plan_node(sample_state)
        assert result["errors"] == ["API timeout"]
        assert result["current_plan"] == ""

    def test_passes_context_files(self, sample_state: CommitteeState, mock_claude_success):
        sample_state["context_files"] = ["def hello(): pass"]
        plan_node(sample_state)
        call_args = mock_claude_success.call_args
        assert "hello" in call_args.kwargs.get("prompt", call_args[1].get("prompt", ""))

    def test_passes_wiki_cross_refs(self, sample_state: CommitteeState, mock_claude_success):
        sample_state["wiki_cross_refs"] = ["transformer-architecture"]
        plan_node(sample_state)
        call_args = mock_claude_success.call_args
        prompt = call_args.kwargs.get("prompt", call_args[1].get("prompt", ""))
        assert "transformer-architecture" in prompt
