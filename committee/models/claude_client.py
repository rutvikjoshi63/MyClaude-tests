"""Anthropic Claude client with retry and structured error handling."""

from __future__ import annotations

import os
import time

from tenacity import retry, stop_after_attempt, wait_exponential

from committee.config import TIMEOUTS
from committee.models.base import LLMResponse


def _get_client():  # noqa: ANN202 — lazy import
    import anthropic

    return anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", ""))


@retry(
    stop=stop_after_attempt(TIMEOUTS.retry_attempts),
    wait=wait_exponential(
        min=TIMEOUTS.retry_min_wait, max=TIMEOUTS.retry_max_wait
    ),
    reraise=True,
)
def _call(model: str, system: str, prompt: str, timeout: int) -> LLMResponse:
    client = _get_client()
    start = time.monotonic()
    response = client.messages.create(
        model=model,
        max_tokens=4096,
        system=system,
        messages=[{"role": "user", "content": prompt}],
        timeout=timeout,
    )
    latency = (time.monotonic() - start) * 1000
    return LLMResponse(
        model=model,
        content=response.content[0].text,
        input_tokens=response.usage.input_tokens,
        output_tokens=response.usage.output_tokens,
        latency_ms=latency,
    )


def call_claude(
    model: str,
    system: str,
    prompt: str,
    timeout: int | None = None,
) -> LLMResponse:
    """Call Claude with retries. Never raises — returns error in LLMResponse."""
    timeout = timeout or TIMEOUTS.planner_timeout
    try:
        return _call(model, system, prompt, timeout)
    except Exception as exc:
        return LLMResponse(
            model=model,
            content="",
            error=f"Claude API error: {exc}",
        )
