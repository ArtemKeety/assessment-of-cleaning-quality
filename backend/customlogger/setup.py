"""Colored console logging for the API process and Celery worker."""

import logging
import os
import sys

from .formatters import ColoredFormatter, enable_windows_ansi


_configured = False

# Uvicorn and Celery often attach their own handlers.
# Those records would otherwise skip our root handler.
_FRAMEWORK_LOGGERS = (
    "uvicorn",
    "uvicorn.error",
    "uvicorn.access",
    "celery",
    "celery.task",
    "celery.worker",
    "celery.app.trace",
    "kombu",
)


class ColoredConsoleHandler(logging.StreamHandler):
    """Stdout handler that always uses ColoredFormatter."""

    def __init__(self, level: int) -> None:
        super().__init__(sys.stdout)
        self.setLevel(level)
        self.setFormatter(ColoredFormatter())


def resolve_log_level(level: int | str | None = None) -> int:
    if isinstance(level, int):
        return level

    if level is None:
        level_name = os.getenv("LOG_LEVEL", "INFO")
    else:
        level_name = level

    resolved = getattr(logging, level_name.upper(), None)
    if isinstance(resolved, int):
        return resolved

    return logging.INFO


def logger_has_our_handler(logger: logging.Logger) -> bool:
    return any(isinstance(handler, ColoredConsoleHandler) for handler in logger.handlers)


def apply_colored_format(logger: logging.Logger, level: int) -> None:
    logger.setLevel(level)
    for handler in logger.handlers:
        handler.setFormatter(ColoredFormatter())
        handler.setLevel(level)


def configure_root_logger(level: int) -> None:
    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    if logger_has_our_handler(root_logger):
        apply_colored_format(root_logger, level)
        return

    root_logger.addHandler(ColoredConsoleHandler(level))


def configure_framework_loggers(level: int) -> None:
    for logger_name in _FRAMEWORK_LOGGERS:
        logger = logging.getLogger(logger_name)
        logger.setLevel(level)

        # Own handlers mean records stay here and never reach root.
        if logger.handlers:
            apply_colored_format(logger, level)


def setup_logging(level: int | str | None = None) -> None:
    """Enable colored console logs. Safe to call from API startup and Celery."""
    global _configured

    log_level = resolve_log_level(level)
    enable_windows_ansi()
    configure_root_logger(log_level)
    configure_framework_loggers(log_level)

    _configured = True


def get_logger(name: str) -> logging.Logger:
    if not _configured:
        setup_logging()
    return logging.getLogger(name)


def level_for_status(status_code: int) -> int:
    if status_code >= 500:
        return logging.ERROR
    if status_code >= 400:
        return logging.WARNING
    return logging.INFO
