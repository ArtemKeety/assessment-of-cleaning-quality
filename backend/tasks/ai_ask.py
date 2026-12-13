"""Запрос к VLM: эталон + грязное фото → сырой текст ответа."""

from __future__ import annotations

import os
import re
from typing import Any

from openai import OpenAI

from configuration import (
    AI_API_BASE,
    AI_API_KEY,
    AI_MAX_TOKENS,
    AI_MODEL,
    AI_TEMPERATURE,
    AI_TOP_P,
)
from customlogger import LOGGER
from utils import encoding_file

client = OpenAI(
    base_url=AI_API_BASE,
    api_key=AI_API_KEY,
)

PROMPT = """
Оцени чистоту ФОТО 2 относительно ФОТО 1.
Порядок фиксирован: первое изображение = ФОТО 1 (референс), второе = ФОТО 2 (оценка).
Не меняй порядок и не рассуждай о том, какое «должно» быть чище.

Ответь ТОЛЬКО одним JSON без markdown и без текста вокруг:

{"matched":true,"deficiencies":"...","score":0,"recommendations":"...","boxes":[{"x":0.1,"y":0.2,"w":0.3,"h":0.2,"label":"пятно"}]}

Правила:
- оценивай только ФОТО 2; boxes и score относятся к ФОТО 2
- x,y,w,h в 0..1 относительно ФОТО 2; boxes максимум 8; если чисто — []
- matched=true, если та же комната/ракурс; иначе matched=false и score=0
- если ФОТО 2 чистое — score высокий, deficiencies="не обнаружено", boxes=[]
- если ФОТО 2 грязное — score низкий, перечисли недостатки и boxes
- score целое 0..10; deficiencies и recommendations — короткие строки на русском
- все поля обязательны; без рассуждений
"""

# Qwen3/vLLM/LiteLLM: thinking гасится через chat_template_kwargs.
# Корневой enable_thinking оставляем для прокси, которые ждут именно его.
_EXTRA_BODY: dict[str, Any] = {
    "enable_thinking": False,
    "chat_template_kwargs": {"enable_thinking": False},
}


def ask_model(clear: str, dirty: str) -> str:
    """Отправляет эталон и грязное фото в VLM, возвращает сырой текст ответа."""
    completion = client.chat.completions.create(
        model=AI_MODEL,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": PROMPT},
                    {"type": "text", "text": "ФОТО 1 (референс):"},
                    _image_part(clear),
                    {"type": "text", "text": "ФОТО 2 (оценка):"},
                    _image_part(dirty),
                ],
            }
        ],
        max_tokens=AI_MAX_TOKENS,
        temperature=AI_TEMPERATURE,
        top_p=AI_TOP_P,
        extra_body=_EXTRA_BODY,
    )

    if completion.usage is not None:
        LOGGER.info(
            "Tokens: prompt=%s completion=%s",
            completion.usage.prompt_tokens,
            completion.usage.completion_tokens,
        )

    if not completion.choices:
        raise RuntimeError("Empty model response: no choices")

    choice = completion.choices[0]
    message = choice.message
    content = _message_text(message)
    if not content:
        dump = message.model_dump() if hasattr(message, "model_dump") else repr(message)
        LOGGER.error(
            "Empty/non-JSON model response: finish_reason=%s message=%s",
            getattr(choice, "finish_reason", None),
            dump,
        )
        raise RuntimeError("Empty model response")
    return content


def _message_text(message: Any) -> str:
    """
    Берёт ответ модели.

    content — основной путь.
    reasoning_content — только если там есть JSON-объект (иначе это thinking-проза).
    """
    content = getattr(message, "content", None)
    if isinstance(content, str):
        extracted = _extract_json_blob(content)
        if extracted:
            return extracted

    reasoning = getattr(message, "reasoning_content", None)
    if isinstance(reasoning, str):
        extracted = _extract_json_blob(reasoning)
        if extracted:
            LOGGER.warning("Extracted JSON from reasoning_content (content was empty/non-JSON)")
            return extracted
        if reasoning.strip():
            LOGGER.warning(
                "reasoning_content present but no JSON (thinking leak), len=%s",
                len(reasoning),
            )

    return ""


def _extract_json_blob(text: str) -> str:
    """Возвращает подстроку с JSON-объектом или пустую строку."""
    text = text.strip()
    if not text:
        return ""
    if text.startswith("{") and text.endswith("}"):
        return text
    match = re.search(r"\{[\s\S]*\}", text)
    return match.group(0) if match else ""


def _image_part(path: str) -> dict[str, Any]:
    """Собирает блок image_url для messages content."""
    return {
        "type": "image_url",
        "image_url": {
            "url": f"data:{_mime(path)};base64,{encoding_file(path)}",
            "detail": "auto",
        },
    }


def _mime(path: str) -> str:
    """MIME-тип файла по расширению."""
    match os.path.basename(path).split(".")[-1].lower():
        case "jpg" | "jpeg":
            return "image/jpeg"
        case "png":
            return "image/png"
        case _:
            return "image/jpeg"
