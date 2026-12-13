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


def ask_model(clear: str, dirty: str) -> str:
    """Отправляет эталон и грязное фото в VLM, возвращает JSON-текст."""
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
        extra_body={
            "enable_thinking": False,
            "chat_template_kwargs": {"enable_thinking": False},
        },
    )

    if not completion.choices:
        raise RuntimeError("Empty model response")

    content = _message_text(completion.choices[0].message)
    if not content:
        raise RuntimeError("Empty model response")
    return content


def _message_text(message: Any) -> str:
    """JSON из content, иначе из reasoning_content."""
    for raw in (getattr(message, "content", None), getattr(message, "reasoning_content", None)):
        if isinstance(raw, str):
            match = re.search(r"\{[\s\S]*\}", raw)
            if match:
                return match.group(0)
    return ""


def _image_part(path: str) -> dict[str, Any]:
    return {
        "type": "image_url",
        "image_url": {
            "url": f"data:{_mime(path)};base64,{encoding_file(path)}",
            "detail": "auto",
        },
    }


def _mime(path: str) -> str:
    match os.path.basename(path).split(".")[-1].lower():
        case "jpg" | "jpeg":
            return "image/jpeg"
        case "png":
            return "image/png"
        case _:
            return "image/jpeg"
