from __future__ import annotations

from typing import Any

from app.capabilities.registry import register
from app.capabilities.llm_client import get_client, chat

MOCK_TRANSLATIONS = {
    "zh": "这是一段模拟翻译结果。",
    "en": "This is a mock translation result.",
    "ja": "これはモック翻訳結果です。",
}


@register("text_translate")
async def text_translate(input_data: dict[str, Any]) -> dict[str, Any]:
    text = input_data.get("text")
    if not text:
        raise ValueError("'text' field is required")

    target_lang = input_data.get("target_lang", "en")

    if get_client() is not None:
        prompt = (
            f"Translate the following text into {target_lang}. "
            "Return ONLY the translated text, no extra commentary."
        )
        result = await chat(prompt, text)
    else:
        result = MOCK_TRANSLATIONS.get(target_lang, f"[mock {target_lang}] {text}")

    return {"result": result, "target_lang": target_lang}
