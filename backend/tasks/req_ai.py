from celery_app import celery_app
from database.sync_psql import SyncPsql
from openai import APIConnectionError, APIError, APITimeoutError
from .pipline import assess_cleaning, draw_dirt_boxes
from configuration import FLAT_FOLDER_PATH, RAW_REPORT_FOLDER_PATH


@celery_app.task(
    bind=True,
    ignore_result=False,
    soft_time_limit=3600,
    time_limit=3900,
)
def request_from_ai(self, report_id: int, photos: tuple[tuple[str, str], ...]):
    """Оркестратор: task_id=report_id, пишет PROGRESS step/count для SSE."""
    count = len(photos)
    self.update_state(state="PROGRESS", meta={"step": 0, "count": count})

    with SyncPsql()() as conn:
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
        assess_one_part.apply(
            args=(report_id, part_ids[idx], dirty_photo, clear_photo),
        ).get()

        self.update_state(
            state="PROGRESS",
            meta={"step": idx + 1, "count": count},
        )


@celery_app.task(
    bind=True,
    max_retries=3,
    default_retry_delay=60,
    soft_time_limit=180,
    time_limit=240,
    autoretry_for=(
        APIError,
        APIConnectionError,
        APITimeoutError,
        ConnectionError,
        RuntimeError,
    ),
    dont_autoretry_for=(FileNotFoundError, ValueError),
)
def assess_one_part(
    self,
    report_id: int,
    part_id: int,
    dirty_photo: str,
    clear_photo: str,
):
    dirty = RAW_REPORT_FOLDER_PATH / dirty_photo
    clear = FLAT_FOLDER_PATH / clear_photo

    if not clear.is_file() or not dirty.is_file():
        raise FileNotFoundError(
            f"Missing photos for report_id={report_id}: clear={clear}, dirty={dirty}"
        )

    assessment = assess_cleaning(clear, dirty)
    image_path = draw_dirt_boxes(dirty, assessment.boxes)

    with SyncPsql()() as conn:
        conn.execute(
            """
                UPDATE report_part SET
                info = %s,
                path = %s
                WHERE id = %s
            """,
            (assessment.comment, image_path, part_id),
        )
