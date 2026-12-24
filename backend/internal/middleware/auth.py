from fastapi_babel import _
from typing import Annotated
from database import RedisSession
from secrets import compare_digest
from .error import CustomHTTPException
from fastapi import Request, Depends, Response
from configuration import LIFE_TIME, HTTP_ONLY, SECURE_CONNECTION
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from ..models import UserData

secure = HTTPBearer(auto_error=False)

Credentials = Annotated[HTTPAuthorizationCredentials, Depends(secure)]

async def user_identy(
        request: Request,
        response: Response,
        credentials: Credentials,
):
    session = request.cookies.get("session")

    if not session and credentials and credentials.scheme.lower() == "bearer":
        session = credentials.credentials

    if not session:
        raise CustomHTTPException(status_code=401, detail=_("Credentials not found"))

    redis: RedisSession = request.app.state.redis_pool

    data = await redis.get_client_data(session)
    if data is None:
        raise CustomHTTPException(status_code=401, detail=_("Session expired"))

    cur_agent = request.headers.get("User-Agent")
    if cur_agent is None:
        raise CustomHTTPException(status_code=401, detail=_("User-Agent header missing"))

    if not compare_digest(cur_agent, data["agent"]):
        raise CustomHTTPException(status_code=401, detail=_("User-Agent does not match"))

    data["session"] = session

    await redis.new_expire(session)

    response.set_cookie(
        "session",
        value=session,
        max_age=LIFE_TIME,
        httponly=HTTP_ONLY,
        expires=LIFE_TIME,
        secure=SECURE_CONNECTION,
    )

    request.state.user_id = data["id"]

    return data

UserIdenty = Annotated[UserData,  Depends(user_identy)]










