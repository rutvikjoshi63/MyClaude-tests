"""Tests for wiki frontmatter generation."""

import yaml

from committee.wiki.frontmatter import generate_frontmatter


class TestGenerateFrontmatter:
    def test_produces_valid_yaml(self):
        result = generate_frontmatter(
            title="Test Analysis",
            task_type="code-review",
            tags=["security"],
            model_planner="claude-opus-4-6",
            model_critics=["gemini-3.1-pro", "gpt-5.1"],
            iterations=2,
            consensus_score=8.5,
        )
        # Should be wrapped in --- fences
        assert result.startswith("---\n")
        assert result.endswith("---\n")

        # Should parse as valid YAML
        content = result.strip("---\n")
        data = yaml.safe_load(content)
        assert data["title"] == "Test Analysis"
        assert data["type"] == "analysis"

    def test_includes_deliberation_block(self):
        result = generate_frontmatter(
            title="Test",
            task_type="architecture-plan",
            tags=[],
            model_planner="claude-opus-4-6",
            model_critics=["gemini-3.1-pro"],
            iterations=3,
            consensus_score=7.2,
        )
        data = yaml.safe_load(result.strip("---\n"))
        delib = data["deliberation"]
        assert delib["model_planner"] == "claude-opus-4-6"
        assert delib["model_critics"] == ["gemini-3.1-pro"]
        assert delib["iterations"] == 3
        assert delib["consensus_score"] == 7.2

    def test_deduplicates_and_sorts_tags(self):
        result = generate_frontmatter(
            title="Test",
            task_type="code-review",
            tags=["security", "code-review", "api"],
            model_planner="claude-opus-4-6",
            model_critics=[],
            iterations=1,
            consensus_score=9.0,
        )
        data = yaml.safe_load(result.strip("---\n"))
        tags = data["tags"]
        assert tags == sorted(set(tags))
        # committee-analysis is always added
        assert "committee-analysis" in tags

    def test_includes_date(self):
        result = generate_frontmatter(
            title="Test",
            task_type="code-review",
            tags=[],
            model_planner="claude-opus-4-6",
            model_critics=[],
            iterations=1,
            consensus_score=8.0,
        )
        data = yaml.safe_load(result.strip("---\n"))
        assert data["created"] is not None
        assert data["updated"] is not None
