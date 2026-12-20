"""Пайплайн assess_cleaning с замоканным ask_model."""

import pytest

import utils.custom_retry as retry_mod
from tasks.pipline import ai_pipeline
from tasks.pipline.ai_types import CleaningAssessment


@pytest.fixture(autouse=True)
def _no_retry_sleep(monkeypatch):
    monkeypatch.setattr(retry_mod.time, "sleep", lambda *_a, **_k: None)


def test_assess_cleaning_happy_path(monkeypatch):
    payload = (
        '{"matched": true, "score": 8, "deficiencies": "пыль", '
        '"recommendations": "протрите", "boxes": ['
        '{"x": 0.1, "y": 0.2, "w": 0.3, "h": 0.2, "label": "пыль"}]}'
    )
    monkeypatch.setattr(ai_pipeline, "ask_model", lambda *_a, **_k: payload)

    result = ai_pipeline.assess_cleaning("clear.png", "dirty.png")

    assert isinstance(result, CleaningAssessment)
    assert "Оценка: 8" in result.comment
    assert len(result.boxes) == 1
    assert result.boxes[0].label == "пыль"


def test_assess_cleaning_retries_on_value_error(monkeypatch):
    calls = {"n": 0}

    def flaky(*_a, **_k):
        calls["n"] += 1
        if calls["n"] < 2:
            return "{not-json"
        return (
            '{"matched": false, "score": 3, "deficiencies": "ракурс", '
            '"recommendations": "переснимите", "boxes": []}'
        )

    monkeypatch.setattr(ai_pipeline, "ask_model", flaky)

    result = ai_pipeline.assess_cleaning("c.png", "d.png")
    assert calls["n"] == 2
    assert "Оценка: 0" in result.comment


def test_assess_cleaning_raises_after_retries(monkeypatch):
    monkeypatch.setattr(ai_pipeline, "ask_model", lambda *_a, **_k: "broken")

    with pytest.raises(ValueError, match="Invalid JSON"):
        ai_pipeline.assess_cleaning("c.png", "d.png")
