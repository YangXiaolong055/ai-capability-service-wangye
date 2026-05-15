from __future__ import annotations

from typing import Any

from app.capabilities.registry import register
from app.capabilities.llm_client import get_client, chat


def _mock_summary(text: str, max_length: int) -> str:
    """Fallback when no LLM API key is configured."""
    sentences = text.replace("!", ".").replace("?", ".").split(".")
    sentences = [s.strip() for s in sentences if s.strip()]
    result = ""
    for s in sentences:
        candidate = f"{result}{s}. " if result else f"{s}. "
        if len(candidate) > max_length:
            break
        result = candidate
    return result.strip() or text[:max_length]


@register("text_summary")
async def text_summary(input_data: dict[str, Any]) -> dict[str, Any]:
    text = input_data.get("text")
    if not text:
        raise ValueError("'text' field is required")

    max_length = input_data.get("max_length", 120)

    if get_client() is not None:
        prompt = (
            f"Summarize the following text in no more than {max_length} characters. "
            "Return ONLY the summary, no extra commentary."
        )
        result = await chat(prompt, text)
        # Trim to max_length as a safeguard
        result = result[:max_length]
    else:
        result = _mock_summary(text, max_length)

    return {"result": result}
