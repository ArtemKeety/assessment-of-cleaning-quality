import os
from collections.abc import Sequence

from PIL import Image, ImageDraw, ImageFont

from configuration import REPORT_FILE_PATH
from customlogger import LOGGER
from .ai_handler import DirtBox


def draw_dirt_boxes(dirty_path: str, boxes: Sequence[DirtBox]) -> str:
    """Draw AI dirt boxes on the dirty photo and save under static/report."""
    base_name = os.path.basename(dirty_path)
    out_path = os.path.join(REPORT_FILE_PATH, base_name)

    try:
        image = Image.open(dirty_path).convert("RGB")
    except OSError as exc:
        LOGGER.error("Failed to open dirty photo %s: %s", dirty_path, exc)
        return "default.gif"

    draw = ImageDraw.Draw(image)
    width, height = image.size
    line_width = max(2, min(width, height) // 250)

    try:
        font = ImageFont.load_default()
    except OSError:
        font = None

    for box in boxes:
        x1 = int(box.x * width)
        y1 = int(box.y * height)
        x2 = int((box.x + box.w) * width)
        y2 = int((box.y + box.h) * height)

        x1, y1 = max(0, x1), max(0, y1)
        x2, y2 = min(width - 1, x2), min(height - 1, y2)
        if x2 <= x1 or y2 <= y1:
            continue

        draw.rectangle((x1, y1, x2, y2), outline=(36, 255, 12), width=line_width)
        if box.label and font is not None:
            label = box.label[:40]
            text_y = max(0, y1 - 12)
            draw.text((x1 + 2, text_y), label, fill=(36, 255, 12), font=font)

    os.makedirs(REPORT_FILE_PATH, exist_ok=True)
    image.save(out_path)
    return base_name

