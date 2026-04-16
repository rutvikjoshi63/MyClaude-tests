"""Synthesizer node — Claude produces the final wiki-formatted output."""

from __future__ import annotations

import re

from committee.config import MODELS, TIMEOUTS
from committee.models.claude_client import call_claude
from committee.prompts import render
from committee.state import CommitteeState


def _slugify(text: str) -> str:
    """Convert text to a kebab-case slug for wiki filenames."""
    slug = text.lower().strip()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"[\s_]+", "-", slug)
    slug = re.sub(r"-+", "-", slug)
    return slug[:80].strip("-")


def synthesize_node(state: CommitteeState) -> dict:
    """Produce final structured wiki output using Claude."""
    prompt = render(
        "synthesizer.j2",
        user_prompt=state["user_prompt"],
        task_type=state["task_type"],
        current_plan=state["current_plan"],
        iterations=state["current_iteration"],
        consensus_reason=state.get("consensus_reason", ""),
        revision_history=state.get("revision_history", []),
        wiki_cross_refs=state.get("wiki_cross_refs", []),
    )

    response = call_claude(
        model=MODELS.planner_model,
        system="You are a technical writer. Produce clean, structured Foam wiki pages.",
        prompt=prompt,
        timeout=TIMEOUTS.planner_timeout,
    )

    slug = _slugify(state["user_prompt"][:60])
    updates: dict = {
        "final_output": response.content,
        "wiki_filename": f"{slug}.md",
    }
    if response.error:
        updates["errors"] = [response.error]
    return updates
