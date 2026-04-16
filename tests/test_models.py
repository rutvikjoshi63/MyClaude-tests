"""Tests for LLM client wrappers — error handling paths."""

from unittest.mock import MagicMock, patch

from committee.models.base import LLMResponse
from committee.models.claude_client import call_claude
from committee.models.gemini_client import call_gemini
from committee.models.openai_client import call_openai


class TestCallClaude:
    @patch("committee.models.claude_client._call")
    def test_success_returns_response(self, mock_call):
        mock_call.return_value = LLMResponse(
            model="claude-opus-4-6",
            content="test output",
            input_tokens=100,
            output_tokens=200,
        )
        result = call_claude("claude-opus-4-6", "system", "prompt")
        assert result.content == "test output"
        assert result.error is None

    @patch("committee.models.claude_client._call")
    def test_error_returns_error_response(self, mock_call):
        mock_call.side_effect = Exception("connection refused")
        result = call_claude("claude-opus-4-6", "system", "prompt")
        assert result.error is not None
        assert "connection refused" in result.error
        assert result.content == ""

    @patch("committee.models.claude_client._call")
    def test_uses_provided_timeout(self, mock_call):
        mock_call.return_value = LLMResponse(model="test", content="ok")
        call_claude("claude-opus-4-6", "sys", "prompt", timeout=30)
        mock_call.assert_called_once_with("claude-opus-4-6", "sys", "prompt", 30)


class TestCallGemini:
    @patch("committee.models.gemini_client._call")
    def test_success_returns_response(self, mock_call):
        mock_call.return_value = LLMResponse(
            model="gemini-3.1-pro",
            content="gemini output",
        )
        result = call_gemini("gemini-3.1-pro", "system", "prompt")
        assert result.content == "gemini output"
        assert result.error is None

    @patch("committee.models.gemini_client._call")
    def test_error_returns_error_response(self, mock_call):
        mock_call.side_effect = Exception("rate limited")
        result = call_gemini("gemini-3.1-pro", "system", "prompt")
        assert result.error is not None
        assert "rate limited" in result.error


class TestCallOpenai:
    @patch("committee.models.openai_client._call")
    def test_success_returns_response(self, mock_call):
        mock_call.return_value = LLMResponse(
            model="gpt-5.1",
            content="gpt output",
        )
        result = call_openai("gpt-5.1", "system", "prompt")
        assert result.content == "gpt output"
        assert result.error is None

    @patch("committee.models.openai_client._call")
    def test_error_returns_error_response(self, mock_call):
        mock_call.side_effect = Exception("invalid api key")
        result = call_openai("gpt-5.1", "system", "prompt")
        assert result.error is not None
        assert "invalid api key" in result.error
