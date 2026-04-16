"""Wiki reader — parse index.md for cross-references."""

from __future__ import annotations

import re
from pathlib import Path

from committee.config import WIKI


def _extract_slugs(index_content: str) -> list[tuple[str, str]]:
    """Extract (slug, description) pairs from wiki index markdown.

    Matches lines like: - [[slug]] — description
    """
    pattern = re.compile(r"- \[\[([^\]]+)\]\]\s*[—–-]\s*(.+)")
    return pattern.findall(index_content)


def find_cross_refs(
    prompt: str,
    wiki_root: Path | None = None,
) -> list[str]:
    """Find existing wiki pages relevant to the user prompt.

    Simple keyword matching: checks if any word from the prompt appears
    in the slug or description of existing wiki entries.
    """
    root = wiki_root or WIKI.wiki_root
    index_path = root / "index.md"
    if not index_path.exists():
        return []

    content = index_path.read_text(encoding="utf-8")
    entries = _extract_slugs(content)

    # Tokenize prompt into keywords (lowercase, 3+ chars)
    keywords = {
        word.lower()
        for word in re.findall(r"\w+", prompt)
        if len(word) >= 3
    }

    matches: list[str] = []
    for slug, description in entries:
        slug_words = set(slug.lower().replace("-", " ").split())
        desc_words = {w.lower() for w in re.findall(r"\w+", description) if len(w) >= 3}
        combined = slug_words | desc_words
        if keywords & combined:
            matches.append(slug)

    return matches
