from pathlib import Path

FILE_SIZE = 10 * 1024 * 1024
__BASE_FOLDER_PATH: Path = Path(__file__).resolve().parent.parent / "static"
FLAT_FOLDER_PATH: Path = __BASE_FOLDER_PATH / "flat"
REPORT_FOLDER_PATH: Path = __BASE_FOLDER_PATH / "report"
RAW_REPORT_FOLDER_PATH: Path = __BASE_FOLDER_PATH / "raw_report"

