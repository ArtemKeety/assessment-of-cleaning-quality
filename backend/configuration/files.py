from pathlib import Path

FILE_SIZE = 10 * 1024 * 1024
__BASE_FILE_PATH: Path = Path(__file__).resolve().parent.parent / "static"
FLAT_FILE_PATH: Path = __BASE_FILE_PATH / "flat"
REPORT_FILE_PATH: Path = __BASE_FILE_PATH / "report"
RAW_REPORT_FILE_PATH: Path = __BASE_FILE_PATH / "raw_report"

