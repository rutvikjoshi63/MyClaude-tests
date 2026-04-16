"""Reviser node — Claude revises the plan based on critique feedback."""

from __future__ import annotations

from committee.config import MODELS, TIMEOUTS
from committee.models.claude_client import call_claude
from committee.prompts import render
from committee.state import CommitteeState, _RESET_SENTINEL


def revise_node(state: CommitteeState) -> dict:
    """Revise the current plan using Claude, incorporating critique feedback."""
    prompt = render(
        "planner_revise.j2",
        user_prompt=state["user_prompt"],
        task_type=state["task_type"],
        current_plan=state["current_plan"],
        current_iteration=state["current_iteration"],
        critiques=state["pending_critiques"],
    )

    response = call_claude(
        model=MODELS.planner_model,
        system="You are a senior software architect revising a plan based on expert feedback.",
        prompt=prompt,
        timeout=TIMEOUTS.planner_timeout,
    )

    updates: dict = {
        "current_plan": response.content if not response.error else state["current_plan"],
        "current_iteration": state["current_iteration"] + 1,
        # Reset critiques for the next round via sentinel
        "pending_critiques": _RESET_SENTINEL,
    }
    if response.error:
        updates["errors"] = [response.error]
    return updates
