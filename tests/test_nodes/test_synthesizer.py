"""Tests for the synthesizer node."""

from unittest.mock import patch

from committee.models.base import LLMResponse
from committee.nodes.synthesizer import _slugify, synthesize_node
from committee.state import CommitteeState, CritiqueResult, Revision, Scores
from tests.conftest import SAMPLE_PLAN


class TestSlugify:
    def test_basic_slugify(self):
        assert _slugify("Review the Authentication Flow") == "review-the-authentication-flow"

    def test_removes_special_chars(self):
        assert _slugify("auth.py: fix bugs!") == "authpy-fix-bugs"

    def test_truncates_at_80_chars(self):
        long_text = "a" * 100
        assert len(_slugify(long_text)) <= 80

    def test_handles_multiple_spaces(self):
        assert _slugify("too   many   spaces") == "too-many-spaces"

    def test_strips_trailing_hyphens(self):
        assert _slugify("trailing -") == "trailing"


class TestSynthesizeNode:
    def _make_state(self) -> CommitteeState:
        return {
            "user_prompt": "Review the authentication flow",
            "task_type": "code-review",
            "context_files": [],
            "wiki_cross_refs": ["transformer-architecture"],
            "current_plan": SAMPLE_PLAN,
            "current_iteration": 2,
            "pending_critiques": [],
            "revision_history": [
                Revision(
                    iteration=1,
                    plan_snapshot="draft",
                    critiques=(CritiqueResult(critic_model="gemini-3.1-pro", scores=Scores(overall=7.0)),),
                ),
            ],
            "consensus_reached": True,
            "consensus_reason": "Consensus reached: avg 8.5",
            "final_output": "",
            "wiki_filename": "",
            "errors": [],
        }

    @patch("committee.nodes.synthesizer.call_claude")
    def test_produces_output(self, mock_claude):
        mock_claude.return_value = LLMResponse(
            model="claude-opus-4-6",
            content="# Auth Analysis\n\nFinal output here.",
        )
        state = self._make_state()
        result = synthesize_node(state)
        assert "Auth Analysis" in result["final_output"]
        assert result["wiki_filename"].endswith(".md")

    @patch("committee.nodes.synthesizer.call_claude")
    def test_generates_slug_from_prompt(self, mock_claude):
        mock_claude.return_value = LLMResponse(
            model="claude-opus-4-6",
            content="# Output",
        )
        state = self._make_state()
        result = synthesize_node(state)
        assert "review-the-authentication-flow" in result["wiki_filename"]

    @patch("committee.nodes.synthesizer.call_claude")
    def test_records_error(self, mock_claude):
        mock_claude.return_value = LLMResponse(
            model="claude-opus-4-6",
            content="",
            error="API error",
        )
        state = self._make_state()
        result = synthesize_node(state)
        assert result["errors"] == ["API error"]

    @patch("committee.nodes.synthesizer.call_claude")
    def test_passes_cross_refs_in_prompt(self, mock_claude):
        mock_claude.return_value = LLMResponse(model="claude-opus-4-6", content="# Output")
        state = self._make_state()
        synthesize_node(state)
        call_args = mock_claude.call_args
        prompt = call_args.kwargs.get("prompt", call_args[1].get("prompt", ""))
        assert "transformer-architecture" in prompt
