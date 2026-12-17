from .db import RedisConfig


class CeleryConfig:
    CELERY_BROKER_URL = f"{RedisConfig()}"
    CELERY_RESULT_BACKEND = f"{RedisConfig()}"
    CELERY_TIMEZONE = "UTC"
    CELERY_ACCEPT_CONTENT = ["application/json"]
    CELERY_TASK_SERIALIZER = "json"
    CELERY_RESULT_SERIALIZER = "json"
    CELERY_WORKER_POOL = "threads"
    CELERY_WORKER_CONCURRENCY = 4
    CELERY_WORKER_PREFETCH_MULTIPLIER = 1
    CELERY_TASK_ACKS_LATE = True
    CELERY_TASK_REJECT_ON_WORKER_LOST = True
    CELERY_TASK_TRACK_STARTED = True

    CELERY_RESULT_EXPIRES = 3600

    CELERY_BROKER_TRANSPORT_OPTIONS = {
        "visibility_timeout": 7200,
        "socket_keepalive": True,
        "retry_on_timeout": True,
        "socket_connect_timeout": 5,
        "max_retries": 3,
    }
    CELERY_BROKER_HEARTBEAT = 10
    CELERY_BROKER_CONNECTION_TIMEOUT = 30
    CELERY_BROKER_CONNECTION_RETRY = True
    CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True
    CELERY_BROKER_CONNECTION_MAX_RETRIES = 3
