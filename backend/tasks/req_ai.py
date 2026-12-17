from celery_app import celery_app
from database.sync_psql import SyncPsql
from openai import APIConnectionError, APIError
from .pipline import assess_cleaning, draw_dirt_boxes
from configuration import FLAT_FOLDER_PATH, RAW_REPORT_FOLDER_PATH


@celery_app.task(
    bind=True,
    max_retries=3,
    default_retry_delay=180,
    ignore_result=False,
    soft_time_limit=600,
    time_limit=720,
    autoretry_for=(APIError, APIConnectionError, ConnectionError, OSError, RuntimeError),
)
def request_from_ai(self, report_id: int, photos: tuple[tuple[str, str], ...]):
    self.update_state(state="PROGRESS", meta={"step": 0, "count": len(photos)})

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
                (assessment.comment, image_path, part_ids[idx]),
            )

        self.update_state(
            state="PROGRESS",
            meta={"step": idx + 1, "count": len(photos)},
        )
