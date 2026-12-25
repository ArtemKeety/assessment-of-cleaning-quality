from celery import Celery
from celery.signals import setup_logging as celery_setup_logging
from configuration import CeleryConfig
from configuration import RedisConfig
from customlogger import setup_logging

_cfg = str(RedisConfig())


@celery_setup_logging.connect
def _configure_celery_logging(**_kwargs) -> None:
    setup_logging()


celery_app = Celery(
    'celery_app',
    broker=_cfg,
    backend=_cfg,
    include=['tasks'],
)
celery_app.config_from_object(CeleryConfig)
celery_app.autodiscover_tasks(["tasks"], force=True)