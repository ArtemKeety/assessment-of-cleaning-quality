import os

from openai import APIConnectionError, APIError

from celery_app import celery_app
from configuration import FLAT_FILE_PATH, RAW_REPORT_FILE_PATH
from customlogger import LOGGER
from database.sync_psql import SyncPsql
from .ai_pipeline import assess_cleaning
from .eq_image import draw_dirt_boxes


@celery_app.task(
    bind=True,
    max_retries=3,
    default_retry_delay=180,
    # Result must be stored: SSE progress watches AsyncResult for SUCCESS.
    ignore_result=False,
    soft_time_limit=600,
    time_limit=720,
    autoretry_for=(APIError, APIConnectionError, ConnectionError, OSError, RuntimeError),
)
def request_from_ai(self, report_id: int, photos: tuple[tuple[str, str], ...]):
    LOGGER.info("celery is starting report_id=%s photos=%s", report_id, len(photos))

    self.update_state(
        state="PROGRESS",
        meta={
            "step": 0,
            "count": len(photos),
        },
    )

    with SyncPsql()() as conn:
        conn.execute(
            "SELECT id FROM report_part WHERE report_id = %s ORDER BY id",
            (report_id,),
        )
        part_ids = [row[0] for row in conn.fetchall()]

    if len(part_ids) != len(photos):
        raise ValueError(
            f"report_part count ({len(part_ids)}) != photos ({len(photos)}) "
            f"for report_id={report_id}"
        )

    for idx, (dirty_photo, clear_photo) in enumerate(photos):
        dirty = os.path.join(RAW_REPORT_FILE_PATH, dirty_photo)
        clear = os.path.join(FLAT_FILE_PATH, clear_photo)

        if not os.path.isfile(clear) or not os.path.isfile(dirty):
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
                (assessment.comment, image_path, part_ids[idx]),
            )

        self.update_state(
            state="PROGRESS",
            meta={
                "step": idx + 1,
                "count": len(photos),
            },
        )

    LOGGER.info("celery is done report_id=%s", report_id)
