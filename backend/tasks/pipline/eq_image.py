
from pathlib import Path
from .ai_types import DirtBox
from functools import lru_cache
from collections.abc import Sequence
from configuration import REPORT_FOLDER_PATH
from PIL import Image, ImageDraw, ImageFont
from PIL.ImageFont import FreeTypeFont, ImageFont as PilImageFont




_FONT_CANDIDATES = (
    Path(r"C:\Windows\Fonts\arialbd.ttf"),
    Path(r"C:\Windows\Fonts\arial.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
)


@lru_cache(maxsize=1)
def _get_font(size: int = 14) -> FreeTypeFont | PilImageFont:
    for path in _FONT_CANDIDATES:
        if not path.is_file():
            continue
        try:
            return ImageFont.truetype(str(path), size=size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def draw_dirt_boxes(dirty_path: str, boxes: Sequence[DirtBox]) -> str | Path:
    """Рисует боксы грязи на фото и сохраняет в static/report."""
    base_name = Path(dirty_path).name
    out_path = REPORT_FOLDER_PATH / base_name

    image = Image.open(dirty_path).convert("RGB")
    draw = ImageDraw.Draw(image)
    width, height = image.size
    line_width = max(2, min(width, height) // 250)
    font = _get_font(20)

    for box in boxes:
        x1 = int(max(box.x * width, 0))
        y1 = int(max(box.y * height, 0))
        x2 = int(min((box.x + box.w) * width, width - 1))
        y2 = int(min((box.y + box.h) * height, height - 1))

        if x2 <= x1 or y2 <= y1:
            continue

        draw.rectangle((x1, y1, x2, y2), outline=(36, 255, 12), width=line_width)
        if box.label:
            label = box.label[:40]
            left, top, right, bottom = font.getbbox(label)
            text_h = bottom - top
            draw.text(
                (x1 + 2, max(0, y1 - text_h - 4)),
                label,
                fill=(36, 255, 12),
                font=font,
            )

    REPORT_FOLDER_PATH.mkdir(exist_ok=True)
    image.save(out_path)
    return base_name
