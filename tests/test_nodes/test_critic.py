"""Tests for the critic node."""

from unittest.mock import patch

from committee.models.base import LLMResponse
from committee.nodes.critic import _parse_critique, critique_node
from committee.state import CommitteeState
from tests.conftest import GOOD_CRITIQUE_JSON, LOW_CRITIQUE_JSON, SAMPLE_PLAN


class TestParseCritique:
    def test_parses_valid_json(self):
        result = _parse_critique(GOOD_CRITIQUE_JSON, "test-model")
        assert result.critic_model == "test-model"
        assert result.scores.overall == 8.5
        assert result.error is None

    def test_parses_json_with_code_fences(self):
        wrapped = f"```json\n{GOOD_CRITIQUE_JSON}\n```"
        result = _parse_critique(wrapped, "test-model")
        assert result.scores.overall == 8.5

    def test_parses_issues(self):
        result = _parse_critique(LOW_CRITIQUE_JSON, "test-model")
        assert len(result.issues) == 1
        assert result.issues[0].severity == "critical"
        assert "CSRF" in result.issues[0].description

    def test_parses_strengths_and_suggestions(self):
        result = _parse_critique(GOOD_CRITIQUE_JSON, "test-model")
        assert len(result.strengths) == 2
        assert len(result.suggestions) == 1


class TestCritiqueNode:
    def _make_state(self, critic_model: str) -> CommitteeState:
        state = {
            "user_prompt": "Review auth flow",
            "task_type": "code-review",
            "context_files": [],
            "wiki_cross_refs": [],
            "current_plan": SAMPLE_PLAN,
            "current_iteration": 1,
            "pending_critiques": [],
            "revision_history": [],
            "consensus_reached": False,
            "consensus_reason": "",
            "final_output": "",
            "wiki_filename": "",
            "errors": [],
            "_critic_model": critic_model,
        }
        return state  # type: ignore

    @patch("committee.nodes.critic.call_gemini")
    def test_gemini_critique_success(self, mock_gemini):
        mock_gemini.return_value = LLMResponse(
            model="gemini-3.1-pro",
            content=GOOD_CRITIQUE_JSON,
        )
        state = self._make_state("gemini-3.1-pro")
        result = critique_node(state)
        critiques = result["pending_critiques"]
        assert len(critiques) == 1
        assert critiques[0].scores.overall == 8.5
        assert critiques[0].error is None

    @patch("committee.nodes.critic.call_openai")
    def test_gpt_critique_success(self, mock_openai):
        mock_openai.return_value = LLMResponse(
            model="gpt-5.1",
            content=GOOD_CRITIQUE_JSON,
        )
        state = self._make_state("gpt-5.1")
        result = critique_node(state)
        critiques = result["pending_critiques"]
        assert len(critiques) == 1
        assert critiques[0].critic_model == "gpt-5.1"

    @patch("committee.nodes.critic.call_gemini")
    def test_api_error_returns_error_critique(self, mock_gemini):
        mock_gemini.return_value = LLMResponse(
            model="gemini-3.1-pro",
            content="",
            error="Gemini API error: rate limited",
        )
        state = self._make_state("gemini-3.1-pro")
        result = critique_node(state)
        critiques = result["pending_critiques"]
        assert len(critiques) == 1
        assert critiques[0].error is not None

    @patch("committee.nodes.critic.call_openai")
    def test_invalid_json_returns_parse_error(self, mock_openai):
        mock_openai.return_value = LLMResponse(
            model="gpt-5.1",
            content="This is not JSON at all",
        )
        state = self._make_state("gpt-5.1")
        result = critique_node(state)
        critiques = result["pending_critiques"]
        assert "parse" in critiques[0].error.lower()

    def test_unknown_model_returns_error(self):
        state = self._make_state("unknown-model")
        result = critique_node(state)
        assert "No dispatcher" in result["pending_critiques"][0].error
