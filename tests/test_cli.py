"""Tests for CLI entry point."""

from unittest.mock import patch

from click.testing import CliRunner

from committee.cli import main
from committee.state import CritiqueResult, Revision, Scores


def _mock_final_state(**overrides):
    """Build a mock final state from graph invocation."""
    base = {
        "user_prompt": "test prompt",
        "task_type": "code-review",
        "context_files": [],
        "wiki_cross_refs": [],
        "current_plan": "final plan",
        "current_iteration": 2,
        "pending_critiques": [],
        "revision_history": [
            Revision(
                iteration=1,
                plan_snapshot="draft",
                critiques=(
                    CritiqueResult(
                        critic_model="gemini-3.1-pro",
                        scores=Scores(overall=8.5),
                    ),
                    CritiqueResult(
                        critic_model="gpt-5.1",
                        scores=Scores(overall=8.0),
                    ),
                ),
            ),
        ],
        "consensus_reached": True,
        "consensus_reason": "Consensus reached: avg 8.25",
        "final_output": "# Test Output\n\nContent here.",
        "wiki_filename": "test-output.md",
        "errors": [],
    }
    return {**base, **overrides}


class TestCli:
    @patch("committee.cli.compile_graph")
    @patch("committee.cli.find_cross_refs", return_value=[])
    def test_basic_invocation(self, mock_refs, mock_compile):
        mock_graph = mock_compile.return_value
        mock_graph.invoke.return_value = _mock_final_state()
        runner = CliRunner()
        result = runner.invoke(main, ["test prompt", "--dry-run"])
        assert result.exit_code == 0
        assert "Committee of LLMs" in result.output

    @patch("committee.cli.compile_graph")
    @patch("committee.cli.find_cross_refs", return_value=[])
    def test_dry_run_shows_no_files_written(self, mock_refs, mock_compile):
        mock_graph = mock_compile.return_value
        mock_graph.invoke.return_value = _mock_final_state()
        runner = CliRunner()
        result = runner.invoke(main, ["test prompt", "--dry-run"])
        assert "Dry run" in result.output

    @patch("committee.cli.compile_graph")
    @patch("committee.cli.find_cross_refs", return_value=[])
    def test_verbose_shows_progress(self, mock_refs, mock_compile):
        mock_graph = mock_compile.return_value
        mock_graph.invoke.return_value = _mock_final_state()
        runner = CliRunner()
        result = runner.invoke(main, ["test prompt", "--dry-run", "--verbose"])
        assert "Running deliberation graph" in result.output

    @patch("committee.cli.compile_graph")
    @patch("committee.cli.find_cross_refs", return_value=[])
    def test_displays_errors(self, mock_refs, mock_compile):
        mock_graph = mock_compile.return_value
        mock_graph.invoke.return_value = _mock_final_state(errors=["API timeout"])
        runner = CliRunner()
        result = runner.invoke(main, ["test prompt", "--dry-run"])
        assert "API timeout" in result.output

    @patch("committee.cli.compile_graph")
    @patch("committee.cli.find_cross_refs", return_value=["transformer-architecture"])
    def test_verbose_shows_cross_refs(self, mock_refs, mock_compile):
        mock_graph = mock_compile.return_value
        mock_graph.invoke.return_value = _mock_final_state()
        runner = CliRunner()
        result = runner.invoke(main, ["test prompt", "--dry-run", "--verbose"])
        assert "transformer-architecture" in result.output

    @patch("committee.cli.compile_graph")
    @patch("committee.cli.find_cross_refs", return_value=[])
    def test_displays_consensus_panel(self, mock_refs, mock_compile):
        mock_graph = mock_compile.return_value
        mock_graph.invoke.return_value = _mock_final_state()
        runner = CliRunner()
        result = runner.invoke(main, ["test prompt", "--dry-run"])
        assert "Consensus" in result.output

    @patch("committee.cli.compile_graph")
    @patch("committee.cli.find_cross_refs", return_value=[])
    def test_task_type_option(self, mock_refs, mock_compile):
        mock_graph = mock_compile.return_value
        mock_graph.invoke.return_value = _mock_final_state()
        runner = CliRunner()
        result = runner.invoke(main, ["test prompt", "--task-type", "architecture-plan", "--dry-run"])
        assert result.exit_code == 0

    @patch("committee.cli.compile_graph")
    @patch("committee.cli.find_cross_refs", return_value=[])
    def test_context_file_option(self, mock_refs, mock_compile, tmp_path):
        mock_graph = mock_compile.return_value
        mock_graph.invoke.return_value = _mock_final_state()
        ctx_file = tmp_path / "test.py"
        ctx_file.write_text("def hello(): pass")
        runner = CliRunner()
        result = runner.invoke(main, ["test prompt", "--context-file", str(ctx_file), "--dry-run"])
        assert result.exit_code == 0

    @patch("committee.cli.compile_graph")
    @patch("committee.cli.find_cross_refs", return_value=[])
    def test_shows_critique_table(self, mock_refs, mock_compile):
        mock_graph = mock_compile.return_value
        mock_graph.invoke.return_value = _mock_final_state()
        runner = CliRunner()
        result = runner.invoke(main, ["test prompt", "--dry-run"])
        # Should contain model names from critique table
        assert "gemini" in result.output.lower() or "gpt" in result.output.lower()
