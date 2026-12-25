import time
from functools import wraps
from customlogger import get_logger


logger = get_logger(__name__)


class CustomRetry:

    __slots__ = ('count', 'delay', 'backoff', 'exceptions')

    def __init__(self, count: int, delay: int = 1, *exc: type[Exception], backoff:int=2):
        self.count = count
        self.delay = delay
        self.exceptions = exc or (Exception, )
        self.backoff = backoff

    def __call__(self, func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            error = self.exceptions[0]
            for attempt in range(self.count):
                try:
                    return func(*args, **kwargs)
                except self.exceptions as e:
                    error = e
                    times = self.delay * (self.backoff ** attempt)
                    if attempt + 1 < self.count:
                        logger.warning(
                            "%s failed (%s: %s); retry %s/%s in %ss",
                            func.__name__,
                            type(e).__name__,
                            e,
                            attempt + 1,
                            self.count,
                            times,
                        )
                        time.sleep(times)
                    else:
                        logger.error(
                            "%s failed after %s attempts: %s: %s",
                            func.__name__,
                            self.count,
                            type(e).__name__,
                            e,
                        )
            raise error
        return wrapper