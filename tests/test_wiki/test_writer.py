"""Tests for wiki writer — analysis pages, index updates, log entries."""

from committee.state import CommitteeState, CritiqueResult, Revision, Scores
from committee.wiki.writer import write_analysis


def _make_final_state(wiki_dir) -> CommitteeState:
    return {
        "user_prompt": "Review the authentication flow",
        "task_type": "code-review",
        "context_files": [],
        "wiki_cross_refs": [],
        "current_plan": "final plan content",
        "current_iteration": 2,
        "pending_critiques": [],
        "revision_history": [
            Revision(
                iteration=1,
                plan_snapshot="draft plan",
                critiques=(
                    CritiqueResult(
                        critic_model="gemini-3.1-pro",
                        scores=Scores(overall=7.0),
                    ),
                    CritiqueResult(
                        critic_model="gpt-5.1",
                        scores=Scores(overall=6.5),
                    ),
                ),
            ),
            Revision(
                iteration=2,
                plan_snapshot="final plan",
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
        "final_output": "# Auth Flow Analysis\n\n## Scope\nReview of auth.",
        "wiki_filename": "review-the-authentication-flow.md",
        "errors": [],
    }


class TestWriteAnalysis:
    def test_creates_analysis_file(self, wiki_dir):
        state = _make_final_state(wiki_dir)
        path = write_analysis(state, wiki_root=wiki_dir)
        assert path.exists()
        content = path.read_text()
        assert "---" in content  # frontmatter
        assert "Auth Flow Analysis" in content

    def test_dry_run_writes_nothing(self, wiki_dir):
        state = _make_final_state(wiki_dir)
        path = write_analysis(state, wiki_root=wiki_dir, dry_run=True)
        assert not path.exists()

    def test_updates_index(self, wiki_dir):
        state = _make_final_state(wiki_dir)
        write_analysis(state, wiki_root=wiki_dir)
        index = (wiki_dir / "index.md").read_text()
        assert "[[review-the-authentication-flow]]" in index
        # Placeholder should be gone
        assert "No analysis pages yet" not in index

    def test_updates_log(self, wiki_dir):
        state = _make_final_state(wiki_dir)
        write_analysis(state, wiki_root=wiki_dir)
        log = (wiki_dir / "log.md").read_text()
        assert "review-the-authentication-flow" in log
        assert "Committee analysis" in log

    def test_frontmatter_includes_deliberation(self, wiki_dir):
        state = _make_final_state(wiki_dir)
        path = write_analysis(state, wiki_root=wiki_dir)
        content = path.read_text()
        assert "deliberation:" in content
        assert "claude-opus-4-6" in content

    def test_creates_analyses_dir_if_missing(self, tmp_path):
        wiki_dir = tmp_path / "wiki"
        wiki_dir.mkdir()
        (wiki_dir / "index.md").write_text("# Wiki Index\n## Analyses (0)\n")
        (wiki_dir / "log.md").write_text("# Log\n")

        state = _make_final_state(wiki_dir)
        path = write_analysis(state, wiki_root=wiki_dir)
        assert path.parent.exists()
        assert path.exists()

    def test_average_score_from_critiques(self, wiki_dir):
        state = _make_final_state(wiki_dir)
        path = write_analysis(state, wiki_root=wiki_dir)
        content = path.read_text()
        # Should contain a consensus_score from the valid critiques
        assert "consensus_score" in content
