"""Wiki writer — write analysis pages, update index and log."""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

from committee.config import MODELS, WIKI
from committee.state import CommitteeState, CritiqueResult
from committee.wiki.frontmatter import generate_frontmatter


def _avg_score(critiques: list[CritiqueResult]) -> float:
    """Calculate average overall score from valid critiques."""
    valid = [c for c in critiques if c.error is None and c.scores.overall > 0]
    if not valid:
        return 0.0
    return sum(c.scores.overall for c in valid) / len(valid)


def _extract_title(content: str) -> str:
    """Extract the first H1 heading from markdown content."""
    match = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
    return match.group(1).strip() if match else "Untitled Analysis"


def _extract_tags(prompt: str, task_type: str) -> list[str]:
    """Extract basic tags from the prompt."""
    tags = [task_type]
    keywords = {"security", "auth", "api", "database", "performance", "migration", "refactor"}
    for word in re.findall(r"\w+", prompt.lower()):
        if word in keywords:
            tags.append(word)
    return tags


def write_analysis(
    state: CommitteeState,
    *,
    wiki_root: Path | None = None,
    dry_run: bool = False,
) -> Path:
    """Write the final analysis to the wiki.

    Creates:
    1. wiki/analyses/{slug}.md — the analysis page
    2. Updates wiki/index.md — adds entry under Analyses
    3. Updates wiki/log.md — adds chronological log entry

    Returns the path to the written analysis file.
    """
    root = wiki_root or WIKI.wiki_root
    analyses_dir = root / "analyses"
    analyses_dir.mkdir(parents=True, exist_ok=True)

    filename = state["wiki_filename"]
    analysis_path = analyses_dir / filename

    # Gather metadata
    all_critiques = [
        c
        for rev in state.get("revision_history", [])
        for c in rev.critiques
    ]
    title = _extract_title(state["final_output"])
    tags = _extract_tags(state["user_prompt"], state["task_type"])
    avg = _avg_score(all_critiques)

    # Build the full page
    frontmatter = generate_frontmatter(
        title=title,
        task_type=state["task_type"],
        tags=tags,
        model_planner=MODELS.planner_model,
        model_critics=[MODELS.critic_gemini_model, MODELS.critic_gpt_model],
        iterations=state["current_iteration"],
        consensus_score=avg,
    )
    full_content = frontmatter + "\n" + state["final_output"]

    if dry_run:
        return analysis_path

    # 1. Write analysis file
    analysis_path.write_text(full_content, encoding="utf-8")

    # 2. Update index.md
    _update_index(root, filename, title)

    # 3. Update log.md
    _update_log(root, filename, title, state)

    return analysis_path


def _update_index(wiki_root: Path, filename: str, title: str) -> None:
    """Add the new analysis to the Analyses section in index.md."""
    index_path = wiki_root / "index.md"
    if not index_path.exists():
        return

    content = index_path.read_text(encoding="utf-8")
    slug = filename.removesuffix(".md")
    entry = f"- [[{slug}]] — {title}"

    # Replace the "no analyses" placeholder or append after the header
    no_analyses = "_No analysis pages yet. Ask Claude to compare or synthesize topics._"
    if no_analyses in content:
        content = content.replace(no_analyses, entry)
    elif "## Analyses" in content:
        # Insert after the last entry in Analyses section (before next ## or end)
        pattern = r"(## Analyses.*?)(\n## |\Z)"
        match = re.search(pattern, content, re.DOTALL)
        if match:
            section = match.group(1).rstrip()
            # Check if entry already exists
            if f"[[{slug}]]" not in section:
                content = content[: match.start()] + section + "\n" + entry + "\n" + content[match.start() + len(match.group(1)):]

    # Update the count in the header
    count_pattern = r"## Analyses \(\d+\)"
    analysis_entries = len(re.findall(r"- \[\[", content.split("## Analyses")[1].split("##")[0])) if "## Analyses" in content else 0
    content = re.sub(count_pattern, f"## Analyses ({analysis_entries})", content)

    # Update last-updated timestamp
    content = re.sub(
        r"Last updated: \d{4}-\d{2}-\d{2}",
        f"Last updated: {datetime.now().strftime('%Y-%m-%d')}",
        content,
    )

    index_path.write_text(content, encoding="utf-8")


def _update_log(wiki_root: Path, filename: str, title: str, state: CommitteeState) -> None:
    """Append a log entry to log.md."""
    log_path = wiki_root / "log.md"
    if not log_path.exists():
        return

    slug = filename.removesuffix(".md")
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    iterations = state["current_iteration"]
    reason = state.get("consensus_reason", "unknown")

    entry = (
        f"\n| {now} | Committee analysis | "
        f"[[{slug}]] | {title} | "
        f"{iterations} iterations, {reason} |"
    )

    content = log_path.read_text(encoding="utf-8")
    content = content.rstrip() + "\n" + entry + "\n"
    log_path.write_text(content, encoding="utf-8")
