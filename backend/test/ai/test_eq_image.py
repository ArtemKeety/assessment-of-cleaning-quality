"""Unit-проверки отрисовки боксов (без сети / AI)."""

from pathlib import Path

import pytest
from PIL import Image

from tasks.pipline.ai_types import DirtBox
from tasks.pipline import eq_image


@pytest.fixture
def dirty_png(tmp_path: Path) -> Path:
    path = tmp_path / "dirty_sample.png"
    Image.new("RGB", (200, 150), color=(30, 30, 30)).save(path)
    return path


def test_draw_dirt_boxes_saves_under_report_folder(dirty_png: Path, tmp_path: Path, monkeypatch):
    out_dir = tmp_path / "report"
    monkeypatch.setattr(eq_image, "REPORT_FOLDER_PATH", out_dir)

    name = eq_image.draw_dirt_boxes(
        str(dirty_png),
        [DirtBox(x=0.1, y=0.2, w=0.3, h=0.25, label="пятно")],
    )

    assert name == dirty_png.name
    out = out_dir / dirty_png.name
    assert out.is_file()
    assert out.stat().st_size > 0


def test_draw_dirt_boxes_skips_degenerate_and_draws_valid(dirty_png: Path, tmp_path: Path, monkeypatch):
    out_dir = tmp_path / "report"
    monkeypatch.setattr(eq_image, "REPORT_FOLDER_PATH", out_dir)

    eq_image.draw_dirt_boxes(
        str(dirty_png),
        [
            DirtBox(x=0.1, y=0.1, w=0.0, h=0.2, label="zero"),
            DirtBox(x=0.2, y=0.3, w=0.4, h=0.3, label="ок"),
        ],
    )

    out = Image.open(out_dir / dirty_png.name).convert("RGB")
    # зелёный контур бокса должен появиться на кадре
    greens = sum(1 for px in out.getdata() if px[1] > 200 and px[0] < 80)
    assert greens > 0


def test_get_font_loads_bold_system_face():
    font = eq_image._get_font(20)
    # кириллица: разные глифы, не один .notdef
    masks = {bytes(font.getmask(ch, mode="L")) for ch in ("Я", "я", "Ё")}
    assert len(masks) == 3
