import time
from functools import wraps
from customlogger import LOGGER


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
                    LOGGER.error(f"{type(e).__name__}: {e}, sleeping {times} seconds")
                    time.sleep(times)
            raise error
        return wrapper