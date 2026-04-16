"""Google Gemini client with retry and structured error handling."""

from __future__ import annotations

import os
import time

from tenacity import retry, stop_after_attempt, wait_exponential

from committee.config import TIMEOUTS
from committee.models.base import LLMResponse


def _get_model(model_name: str):  # noqa: ANN202 — lazy import
    import google.generativeai as genai

    genai.configure(api_key=os.environ.get("GOOGLE_API_KEY", ""))
    return genai.GenerativeModel(model_name)


@retry(
    stop=stop_after_attempt(TIMEOUTS.retry_attempts),
    wait=wait_exponential(
        min=TIMEOUTS.retry_min_wait, max=TIMEOUTS.retry_max_wait
    ),
    reraise=True,
)
def _call(model_name: str, system: str, prompt: str, timeout: int) -> LLMResponse:
    model = _get_model(model_name)
    full_prompt = f"{system}\n\n{prompt}"
    start = time.monotonic()
    response = model.generate_content(
        full_prompt,
        request_options={"timeout": timeout},
    )
    latency = (time.monotonic() - start) * 1000

    usage = getattr(response, "usage_metadata", None)
    input_tokens = getattr(usage, "prompt_token_count", 0) if usage else 0
    output_tokens = getattr(usage, "candidates_token_count", 0) if usage else 0

    return LLMResponse(
        model=model_name,
        content=response.text,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        latency_ms=latency,
    )


def call_gemini(
    model: str,
    system: str,
    prompt: str,
    timeout: int | None = None,
) -> LLMResponse:
    """Call Gemini with retries. Never raises — returns error in LLMResponse."""
    timeout = timeout or TIMEOUTS.critic_timeout
    try:
        return _call(model, system, prompt, timeout)
    except Exception as exc:
        return LLMResponse(
            model=model,
            content="",
            error=f"Gemini API error: {exc}",
        )
