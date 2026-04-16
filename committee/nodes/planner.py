"""Planner node — Claude generates the initial plan."""

from __future__ import annotations

from committee.config import MODELS, TIMEOUTS
from committee.models.claude_client import call_claude
from committee.prompts import render
from committee.state import CommitteeState


def plan_node(state: CommitteeState) -> dict:
    """Generate an initial plan using Claude Opus."""
    prompt = render(
        "planner_initial.j2",
        user_prompt=state["user_prompt"],
        task_type=state["task_type"],
        context_files=state.get("context_files", []),
        wiki_cross_refs=state.get("wiki_cross_refs", []),
    )

    response = call_claude(
        model=MODELS.planner_model,
        system="You are a senior software architect. Produce detailed, actionable plans.",
        prompt=prompt,
        timeout=TIMEOUTS.planner_timeout,
    )

    updates: dict = {"current_plan": response.content, "current_iteration": 1}
    if response.error:
        updates["errors"] = [response.error]
    return updates
