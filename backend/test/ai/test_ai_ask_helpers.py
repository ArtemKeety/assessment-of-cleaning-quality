"""Хелперы ask_model без сетевых вызовов."""

from types import SimpleNamespace

import pytest

from tasks.pipline.ai_ask import message_text, mime


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("a.JPG", "image/jpeg"),
        ("b.jpeg", "image/jpeg"),
        ("c.png", "image/png"),
        ("d.PNG", "image/png"),
        ("e.webp", "image/jpeg"),
        ("noext", "image/jpeg"),
    ],
)
def test_mime_by_suffix(path, expected):
    assert mime(path) == expected


def test_message_text_extracts_json_object():
    msg = SimpleNamespace(content='преамбула {"matched": true, "score": 1} хвост')
    assert message_text(msg) == '{"matched": true, "score": 1}'


def test_message_text_empty_when_no_json():
    assert message_text(SimpleNamespace(content="нет json")) == ""
    assert message_text(SimpleNamespace(content=None)) == ""
