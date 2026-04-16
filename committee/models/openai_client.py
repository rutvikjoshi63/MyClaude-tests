"""OpenAI GPT client with retry and structured error handling."""

from __future__ import annotations

import os
import time

from tenacity import retry, stop_after_attempt, wait_exponential

from committee.config import TIMEOUTS
from committee.models.base import LLMResponse


def _get_client():  # noqa: ANN202 — lazy import
    import openai

    return openai.OpenAI(api_key=os.environ.get("OPENAI_API_KEY", ""))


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
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        timeout=timeout,
    )
    latency = (time.monotonic() - start) * 1000

    usage = response.usage
    return LLMResponse(
        model=model,
        content=response.choices[0].message.content or "",
        input_tokens=usage.prompt_tokens if usage else 0,
        output_tokens=usage.completion_tokens if usage else 0,
        latency_ms=latency,
    )


def call_openai(
    model: str,
    system: str,
    prompt: str,
    timeout: int | None = None,
) -> LLMResponse:
    """Call OpenAI with retries. Never raises — returns error in LLMResponse."""
    timeout = timeout or TIMEOUTS.critic_timeout
    try:
        return _call(model, system, prompt, timeout)
    except Exception as exc:
        return LLMResponse(
            model=model,
            content="",
            error=f"OpenAI API error: {exc}",
        )
