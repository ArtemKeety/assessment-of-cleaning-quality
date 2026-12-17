from pathlib import Path


_ROOT = Path(__file__).resolve().parent.parent.parent / "static"
if not _ROOT.exists():
    raise ValueError("static path not found")



def sample_pairs() -> list[tuple[Path, Path]]:
    """Тестовые пары clear_flat_N / dirty_flat_N из static/."""
    flat_dir: Path = _ROOT / "flat"
    raw_dir: Path = _ROOT / "raw_report"
    return [
        (
            flat_dir /  f"clear_flat_{1}.png",
            raw_dir /  f"dirty_flat_{1}.png",
        ),
        (
            flat_dir /  f"clear_flat_{2}.png",
            raw_dir /  f"dirty_flat_{2}.png",
        ),
        (
            flat_dir /  f"clear_flat_{3}.png",
            raw_dir /  f"dirty_flat_{3}.png",
        ),
        #error case
        (
            flat_dir /  f"clear_flat_{1}.png",
            flat_dir /  f"clear_flat_{1}.png",
        ),
        (
            raw_dir / f"dirty_flat_{1}.png",
            raw_dir / f"dirty_flat_{1}.png",
        ),
        (
            raw_dir / f"dirty_flat_{1}.png",
            flat_dir /  f"clear_flat_{1}.png",
        ),

    ]


def main() -> None:
    from PIL import Image
    from configuration import AI_API_BASE, AI_MODEL, REPORT_FOLDER_PATH
    from tasks.pipline.ai_pipeline import assess_cleaning
    from tasks.pipline.ai_types import CleaningAssessment
    from tasks.pipline.eq_image import draw_dirt_boxes

    REPORT_FOLDER_PATH.mkdir(exist_ok=True)
    print(f"Using {AI_MODEL} @ {AI_API_BASE}")

    for clear_path, dirty_path in sample_pairs():
        result: CleaningAssessment = assess_cleaning(clear_path, dirty_path)
        image_name: Path = draw_dirt_boxes(dirty_path, result.boxes)
        out_path: Path = REPORT_FOLDER_PATH / image_name

        print(result.comment)
        print(f"boxes ({len(result.boxes)}): {result.boxes}")
        print(f"saved: {out_path}")
        try:
            Image.open(out_path).show()
        except OSError as exc:
            print(f"cannot open preview: {exc}")
        print("---")


if __name__ == "__main__":
    main()
