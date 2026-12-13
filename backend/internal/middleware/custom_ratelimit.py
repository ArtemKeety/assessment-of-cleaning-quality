from typing import Any
from fastapi_babel import _
from .auth import UserIdenty
from datetime import timedelta
from dataclasses import dataclass
from .error import CustomHTTPException
from fastapi import Request, Response
from fastapi_limiter.depends import RateLimiter


@dataclass(slots=True, frozen=True)
class CustomRateLimit:
    count: int
    times: timedelta = timedelta(seconds=1)

    @staticmethod
    async def __get_user_id(r: Request):
        return f"user_id:{r.state.user_id}"

    async def __call__(self, r: Request, res: Response, user_data: UserIdenty) -> Any:
        limit = RateLimiter(
            times=self.count,
            seconds=int(self.times.total_seconds()),
            identifier=self.__get_user_id,
            callback=self.__callback,
        )
        await limit(request=r, response=res)
        return user_data

    @staticmethod
    async def __callback(request: Request, response: Response, pexpire: int):
        raise CustomHTTPException(status_code=429, detail=_("Too many requests"))
