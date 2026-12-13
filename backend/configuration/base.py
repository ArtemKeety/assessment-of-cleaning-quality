import os
import sys

from . import env as _env  # noqa: F401

MAX_CONNECTIONS = int(os.getenv("MAX_CONNECTIONS"))
MIN_CONNECTIONS = int(os.getenv("MIN_CONNECTIONS"))
LIFE_TIME = int(os.getenv("LIFE_TIME"))
TIMEOUT = int(os.getenv("TIMEOUT"))
WORKERS = int(os.getenv("WORKERS")) if not sys.platform.startswith("win") else 1
