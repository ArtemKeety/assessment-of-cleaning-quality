import re
from typing import Any
from pathlib import Path
from httpx import Timeout
from openai import OpenAI
from .ai_types import PathLike
from utils import encoding_file, CustomRetry
from openai import APIConnectionError, APIError, APITimeoutError
from configuration import (
    AI_API_BASE,
    AI_API_KEY,
    AI_MAX_TOKENS,
    AI_MODEL,
    AI_TEMPERATURE,
    AI_TOP_P,
)



client = OpenAI(
    base_url=AI_API_BASE,
    api_key=AI_API_KEY,
    timeout=Timeout(15.0, connect=5)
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

@CustomRetry(
    5,
    1,
    APIError,
    APIConnectionError,
    APITimeoutError,
    ConnectionError,
    RuntimeError,
)
def ask_model(clear: PathLike, dirty: PathLike) -> str:
    """Отправляет эталон и грязное фото в VLM, возвращает JSON-текст."""
    completion = client.chat.completions.create(
        model=AI_MODEL,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": PROMPT},
                    {"type": "text", "text": "ФОТО 1 (референс):"},
                    image_part(clear),
                    {"type": "text", "text": "ФОТО 2 (оценка):"},
                    image_part(dirty),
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

    content = message_text(completion.choices[0].message)
    if not content:
        raise RuntimeError("Empty model response")
    return content


def message_text(message) -> str:
    mes = message.content
    if not isinstance(mes, str):
        return ""
    found = re.search(r"\{.*\}", mes, re.DOTALL)
    return found.group(0) if found else ""


def image_part(path: PathLike) -> dict[str, Any]:
    return {
        "type": "image_url",
        "image_url": {
            "url": f"data:{mime(path)};base64,{encoding_file(path)}",
            "detail": "auto",
        },
    }


def mime(path: PathLike) -> str:
    match Path(path).suffix.lower():
        case ".jpg" | ".jpeg":
            return "image/jpeg"
        case ".png":
            return "image/png"
        case _:
            return "image/jpeg"
