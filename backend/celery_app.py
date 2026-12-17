from celery import Celery
from configuration import CeleryConfig
from configuration import RedisConfig

_cfg = str(RedisConfig())

celery_app = Celery(
    'celery_app',
    broker=_cfg,
    backend=_cfg,
    include=['tasks'],
)
celery_app.config_from_object(CeleryConfig, namespace='CELERY')
celery_app.autodiscover_tasks(['tasks'], force=True)