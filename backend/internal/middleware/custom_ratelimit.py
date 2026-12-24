from fastapi_babel import _
from .auth import UserIdenty
from ..models import UserData
from dataclasses import dataclass
from .error import LimiterException
from fastapi import Request, Response
from datetime import datetime, timedelta
from fastapi_limiter.depends import RateLimiter




@dataclass(slots=True, frozen=True)
class CustomRateLimit:
    count: int
    times: timedelta
    uniq_prefix: str

    async def __get_user_id(self, r: Request):
        return f"{self.uniq_prefix}:user_id:{r.state.user_id}"

    async def __call__(self, r: Request, res: Response, user_data: UserIdenty) -> UserData:
        limit = RateLimiter(
            times=self.count,
            seconds=int(self.times.total_seconds()),
            identifier=self.__get_user_id,
            callback=self.__callback,
        )
        await limit(request=r, response=res)
        return user_data

    async def __callback(self, request: Request, response: Response, pexpire: int):
        times = (datetime.min + timedelta(milliseconds=pexpire)).time().isoformat(timespec="seconds")
        message = _("Too many requests:\nlimit of {count} exceeded,\nretry after {times}").format(
            count=self.count,
            times=times,
        )
        raise LimiterException(detail=message)
