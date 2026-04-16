"""Critic node — parameterized node called via Send API for each critic model.

Each invocation receives critic configuration in the state and calls the
appropriate LLM client. The result is appended to pending_critiques via the
custom reducer.
"""

from __future__ import annotations

import json
from typing import Any

from committee.config import MODELS, TIMEOUTS
from committee.models.base import LLMResponse
from committee.models.gemini_client import call_gemini
from committee.models.openai_client import call_openai
from committee.prompts import render
from committee.state import CommitteeState, CritiqueResult, Issue, Scores


def _parse_critique(raw: str, model: str) -> CritiqueResult:
    """Parse JSON critique response into a CritiqueResult."""
    # Strip markdown code fences if present
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        lines = cleaned.split("\n")
        lines = [l for l in lines if not l.strip().startswith("```")]
        cleaned = "\n".join(lines)

    data = json.loads(cleaned)
    scores_raw = data.get("scores", {})
    scores = Scores(
        correctness=float(scores_raw.get("correctness", 0)),
        completeness=float(scores_raw.get("completeness", 0)),
        clarity=float(scores_raw.get("clarity", 0)),
        overall=float(scores_raw.get("overall", 0)),
    )
    issues = tuple(
        Issue(
            severity=i.get("severity", "minor"),
            description=i.get("description", ""),
            suggestion=i.get("suggestion", ""),
        )
        for i in data.get("issues", [])
    )
    strengths = tuple(data.get("strengths", []))
    suggestions = tuple(data.get("suggestions", []))
    return CritiqueResult(
        critic_model=model,
        scores=scores,
        issues=issues,
        strengths=strengths,
        suggestions=suggestions,
    )


# ── Dispatcher mapping ─────────────────────────────────────────────────────


def _get_dispatch() -> dict[str, Any]:
    """Build dispatch table at call time so mocks can intercept."""
    return {
        MODELS.critic_gemini_model: call_gemini,
        MODELS.critic_gpt_model: call_openai,
    }


def critique_node(state: CommitteeState) -> dict:
    """Critique the current plan. Called once per critic via Send API.

    Expects `state["_critic_model"]` to be set by the fan-out function.
    """
    critic_model: str = state["_critic_model"]  # type: ignore[typeddict-item]
    dispatch = _get_dispatch()
    call_fn = dispatch.get(critic_model)

    if call_fn is None:
        return {
            "pending_critiques": [
                CritiqueResult(
                    critic_model=critic_model,
                    error=f"No dispatcher for model: {critic_model}",
                )
            ]
        }

    prompt = render(
        "critic.j2",
        user_prompt=state["user_prompt"],
        task_type=state["task_type"],
        current_plan=state["current_plan"],
        current_iteration=state["current_iteration"],
        context_files=state.get("context_files", []),
    )

    response: LLMResponse = call_fn(
        model=critic_model,
        system="You are a thorough technical critic. Respond with ONLY valid JSON.",
        prompt=prompt,
        timeout=TIMEOUTS.critic_timeout,
    )

    if response.error:
        return {
            "pending_critiques": [
                CritiqueResult(critic_model=critic_model, error=response.error)
            ]
        }

    try:
        result = _parse_critique(response.content, critic_model)
    except (json.JSONDecodeError, KeyError, TypeError) as exc:
        result = CritiqueResult(
            critic_model=critic_model,
            error=f"Failed to parse critique JSON: {exc}",
        )

    return {"pending_critiques": [result]}
