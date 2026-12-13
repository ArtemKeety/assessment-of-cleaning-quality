from typing import Any

from celery_app import celery_app


def get_status(task_id: str) -> tuple[str, dict[str, Any] | None]:
    result = celery_app.AsyncResult(task_id)
    info = result.info
    if info is not None and not isinstance(info, dict):
        # FAILURE may store Exception/str instead of progress meta
        return result.state, None
    return result.state, info
