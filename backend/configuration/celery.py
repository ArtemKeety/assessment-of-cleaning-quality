from .db import RedisConfig


class CeleryConfig:
    broker_url = f"{RedisConfig()}"
    result_backend = f"{RedisConfig()}"
    timezone = "UTC"
    accept_content = ["application/json"]
    task_serializer = "json"
    result_serializer = "json"

    worker_pool = "threads"
    worker_concurrency = 4
    worker_prefetch_multiplier = 1
    worker_hijack_root_logger = False
    worker_redirect_stdouts = False

    task_acks_late = True
    task_reject_on_worker_lost = True
    task_track_started = True
    result_expires = 3600

    broker_transport_options = {
        "visibility_timeout": 7200,
        "socket_keepalive": True,
        "retry_on_timeout": True,
        "socket_connect_timeout": 5,
        "max_retries": 3,
    }
    broker_heartbeat = 10
    broker_connection_timeout = 30
    broker_connection_retry = True
    broker_connection_retry_on_startup = True
    broker_connection_max_retries = 3
