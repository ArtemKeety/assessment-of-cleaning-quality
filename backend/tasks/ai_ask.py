"""Запрос к VLM: эталон + грязное фото → сырой текст ответа."""

from __future__ import annotations

import os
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
Ты ассистент оценки чистоты квартир. Даны 2 фото: 1) чистое эталонное, 2) оцениваемое.
Ответь ТОЛЬКО компактным JSON без markdown и без текста вокруг:

{"matched":true,"deficiencies":"...","score":0,"recommendations":"...","boxes":[{"x":0.1,"y":0.2,"w":0.3,"h":0.2,"label":"пятно"}]}

Правила:
- x,y,w,h в диапазоне 0..1 относительно второго фото (левый верх + ширина/высота)
- boxes: максимум 8 зон грязи/мусора/пятен; если чисто — []
- matched=false и score=0, если сцены не про одну и ту же комнату/ракурс
- deficiencies и recommendations — короткие строки на русском
- score целое 0..10
"""


def ask_model(clear: str, dirty: str) -> str:
    """Отправляет эталон и грязное фото в VLM, возвращает сырой текст ответа."""
    completion = client.chat.completions.create(
        model=AI_MODEL,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": PROMPT},
                    _image_part(clear),
                    _image_part(dirty),
                ],
            }
        ],
        max_tokens=AI_MAX_TOKENS,
        temperature=AI_TEMPERATURE,
        top_p=AI_TOP_P,
        extra_body={"enable_thinking": False},
    )

    if completion.usage is not None:
        LOGGER.info(
            "Tokens: prompt=%s completion=%s",
            completion.usage.prompt_tokens,
            completion.usage.completion_tokens,
        )

    content: str | None = completion.choices[0].message.content
    if not content:
        raise RuntimeError("Empty model response")
    return content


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
