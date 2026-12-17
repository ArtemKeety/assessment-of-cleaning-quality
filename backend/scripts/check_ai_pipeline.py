"""
Smoke-check полной AI-логики: VLM оценка + боксы грязи + отрисовка Pillow.

Запуск из корня проекта:
  .\\.venv\\Scripts\\python.exe scripts\\check_ai_pipeline.py
  .\\.venv\\Scripts\\python.exe scripts\\check_ai_pipeline.py --limit 1
  .\\.venv\\Scripts\\python.exe scripts\\check_ai_pipeline.py --clear static\\flat\\clear_flat_1.png --dirty static\\raw_report\\dirty_flat_1.png
"""

from __future__ import annotations

import argparse
import os
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from configuration import (  # noqa: E402
    AI_API_BASE,
    AI_MODEL,
    FLAT_FOLDER_PATH,
    RAW_REPORT_FOLDER_PATH,
    REPORT_FOLDER_PATH,
)
from tasks.pipline.ai_ask import client  # noqa: E402
from tasks.pipline.ai_pipeline import assess_cleaning  # noqa: E402
from tasks.pipline.eq_image import draw_dirt_boxes  # noqa: E402


def discover_pairs() -> list[tuple[Path, Path]]:
    """Ищет пары clear_* / dirty_* и clear_flat_N / dirty_flat_N."""
    flat_dir = Path(FLAT_FOLDER_PATH)
    raw_dir = Path(RAW_REPORT_FOLDER_PATH)
    pairs: list[tuple[Path, Path]] = []

    for clear in sorted(flat_dir.glob("clear*.png")):
        name = clear.name
        if name.startswith("clear_flat_"):
            dirty_name = name.replace("clear_flat_", "dirty_flat_", 1)
        elif name.startswith("clear_"):
            dirty_name = name.replace("clear_", "dirty_", 1)
        else:
            continue

        dirty = raw_dir / dirty_name
        if dirty.is_file():
            pairs.append((clear, dirty))

    return pairs


def check_config() -> None:
    print("=== config ===")
    print(f"AI_API_BASE = {AI_API_BASE}")
    print(f"AI_MODEL    = {AI_MODEL}")
    print(f"FLAT        = {FLAT_FOLDER_PATH}")
    print(f"RAW         = {RAW_REPORT_FOLDER_PATH}")
    print(f"REPORT OUT  = {REPORT_FOLDER_PATH}")
    print()


def check_api_reachable() -> None:
    print("=== api ping ===")
    try:
        models = client.models.list()
        ids = [m.id for m in getattr(models, "data", [])[:10]]
        print(f"OK models.list() -> {len(getattr(models, 'data', []))} models")
        if ids:
            print("sample:", ", ".join(ids))
        if AI_MODEL not in {m.id for m in getattr(models, "data", [])}:
            print(f"WARN: model '{AI_MODEL}' not in first page of /models (may still work)")
    except Exception as exc:
        print(f"WARN: models.list() failed: {type(exc).__name__}: {exc}")
        print("Продолжаем — некоторые прокси не отдают /models")
    print()


def run_pair(clear: Path, dirty: Path) -> Path:
    print(f"--- pair ---")
    print(f"clear: {clear}")
    print(f"dirty: {dirty}")

    assessment = assess_cleaning(str(clear), str(dirty))
    out_name = draw_dirt_boxes(str(dirty), assessment.boxes)
    out_path = Path(REPORT_FOLDER_PATH) / out_name

    print(f"comment: {assessment.comment}")
    print(f"boxes:   {len(assessment.boxes)}")
    for i, box in enumerate(assessment.boxes, start=1):
        print(
            f"  [{i}] label={box.label!r} "
            f"x={box.x:.3f} y={box.y:.3f} w={box.w:.3f} h={box.h:.3f}"
        )
    print(f"saved:   {out_path} exists={out_path.is_file()} size={out_path.stat().st_size if out_path.is_file() else 0}")
    print()

    if not assessment.comment.strip():
        raise RuntimeError("Empty comment from model")
    if not out_path.is_file() or out_path.stat().st_size <= 0:
        raise RuntimeError(f"Output image was not written: {out_path}")
    return out_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check AI cleaning assessment pipeline")
    parser.add_argument("--limit", type=int, default=0, help="Max pairs to run (0 = all)")
    parser.add_argument("--clear", type=Path, help="Explicit clear photo path")
    parser.add_argument("--dirty", type=Path, help="Explicit dirty photo path")
    parser.add_argument("--skip-ping", action="store_true", help="Skip /models ping")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    os.makedirs(REPORT_FOLDER_PATH, exist_ok=True)

    check_config()
    if not args.skip_ping:
        check_api_reachable()

    if args.clear or args.dirty:
        if not (args.clear and args.dirty):
            print("ERROR: pass both --clear and --dirty")
            return 2
        pairs = [(args.clear.resolve(), args.dirty.resolve())]
    else:
        pairs = discover_pairs()

    if not pairs:
        print("ERROR: no photo pairs found.")
        print(f"Put files like clear_flat_1.png in {FLAT_FOLDER_PATH}")
        print(f"and dirty_flat_1.png in {RAW_REPORT_FOLDER_PATH}")
        return 2

    if args.limit > 0:
        pairs = pairs[: args.limit]

    print(f"=== run {len(pairs)} pair(s) ===\n")
    failed = 0
    for clear, dirty in pairs:
        if not clear.is_file() or not dirty.is_file():
            print(f"FAIL missing files: {clear} / {dirty}")
            failed += 1
            continue
        try:
            run_pair(clear, dirty)
            print("PASS")
        except Exception as exc:
            failed += 1
            print(f"FAIL {type(exc).__name__}: {exc}")
            traceback.print_exc()
            print()

    print("=== summary ===")
    print(f"total={len(pairs)} failed={failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
