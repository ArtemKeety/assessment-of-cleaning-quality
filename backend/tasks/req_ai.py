from celery_app import celery_app
from customlogger import get_logger
from database.sync_psql import SyncPsql
from .pipline import assess_cleaning, draw_dirt_boxes
from openai import APIError, APIConnectionError, APITimeoutError
from configuration import FLAT_FOLDER_PATH, RAW_REPORT_FOLDER_PATH


logger = get_logger(__name__)


@celery_app.task(
    bind=True,
    ignore_result=False,
    soft_time_limit=3600,
    time_limit=3900,
    max_retries=3,
    default_retry_delay=60,
    autoretry_for=(
            APIError,
            APIConnectionError,
            APITimeoutError,
            ConnectionError,
            RuntimeError,
    ),
    dont_autoretry_for=(FileNotFoundError, ValueError),
)
def request_from_ai(self, report_id: int, photos: tuple[tuple[str, str], ...]):
    count = len(photos)
    logger.info("AI task started: report_id=%s parts=%s", report_id, count)
    self.update_state(state="PROGRESS", meta={"step": 0, "count": count})

    with SyncPsql() as conn:
        conn.execute(
            "SELECT id FROM report_part WHERE report_id = %s ORDER BY id",
            (report_id,),
        )
        part_ids = [row[0] for row in conn.fetchall()]

    if len(part_ids) != count:
        raise ValueError(
            f"report_part count ({len(part_ids)}) != photos ({count}) "
            f"for report_id={report_id}"
        )

    for idx, (dirty_photo, clear_photo) in enumerate(photos):
        assess_one_part(report_id, part_ids[idx], dirty_photo, clear_photo)
        self.update_state(
            state="PROGRESS",
            meta={"step": idx + 1, "count": count},
        )
        logger.info(
            "AI task progress: report_id=%s part=%s/%s",
            report_id,
            idx + 1,
            count,
        )

    logger.info("AI task finished: report_id=%s parts=%s", report_id, count)


def assess_one_part(
    report_id: int,
    part_id: int,
    dirty_photo: str,
    clear_photo: str,
) -> None:
    dirty = RAW_REPORT_FOLDER_PATH / dirty_photo
    clear = FLAT_FOLDER_PATH / clear_photo

    if not clear.is_file() or not dirty.is_file():
        raise FileNotFoundError(
            f"Missing photos for report_id={report_id}: clear={clear}, dirty={dirty}"
        )

    logger.info(
        "Assessing part: report_id=%s part_id=%s dirty=%s",
        report_id,
        part_id,
        dirty_photo,
    )
    assessment = assess_cleaning(clear, dirty)
    image_path = draw_dirt_boxes(dirty, assessment.boxes)

    with SyncPsql() as conn:
        conn.execute(
            """
                UPDATE report_part SET
                info = %s,
                path = %s
                WHERE id = %s
            """,
            (assessment.comment, image_path, part_id),
        )
