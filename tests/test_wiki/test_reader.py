"""Tests for wiki reader — cross-reference lookup."""

from committee.wiki.reader import find_cross_refs


class TestFindCrossRefs:
    def test_finds_matching_pages(self, wiki_dir):
        # Add some entries to the index
        index = wiki_dir / "index.md"
        content = index.read_text()
        content = content.replace(
            "## Tags",
            "## Concepts (2)\n\n"
            "- [[authentication-flow]] — JWT-based auth with refresh tokens\n"
            "- [[database-migration]] — Schema migration strategies\n\n"
            "## Tags",
        )
        index.write_text(content)

        refs = find_cross_refs("Review the authentication flow", wiki_root=wiki_dir)
        assert "authentication-flow" in refs

    def test_returns_empty_for_no_match(self, wiki_dir):
        refs = find_cross_refs("quantum computing algorithms", wiki_root=wiki_dir)
        assert refs == []

    def test_returns_empty_for_missing_index(self, tmp_path):
        refs = find_cross_refs("anything", wiki_root=tmp_path / "nonexistent")
        assert refs == []

    def test_case_insensitive_matching(self, wiki_dir):
        index = wiki_dir / "index.md"
        content = index.read_text()
        content = content.replace(
            "## Tags",
            "## Concepts (1)\n\n"
            "- [[SECURITY-review]] — Security audit procedures\n\n"
            "## Tags",
        )
        index.write_text(content)

        refs = find_cross_refs("security review needed", wiki_root=wiki_dir)
        assert "SECURITY-review" in refs

    def test_ignores_short_words(self, wiki_dir):
        index = wiki_dir / "index.md"
        content = index.read_text()
        content = content.replace(
            "## Tags",
            "## Concepts (1)\n\n"
            "- [[or-gate]] — Digital logic OR gate\n\n"
            "## Tags",
        )
        index.write_text(content)

        # "or" is too short (< 3 chars) to match
        refs = find_cross_refs("or", wiki_root=wiki_dir)
        assert refs == []
