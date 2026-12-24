import uuid
from utils import Password
from fastapi_babel import _
from database import RedisSession
from dataclasses import dataclass
from internal.models import UserData
from internal.middleware import CustomHTTPException
from internal.repository import TxManager, IRepository
from internal.shemas import UserRegister, UserLogin, Session


@dataclass(slots=True, frozen=True, init=True)
class UserService:
    Tx: TxManager
    repository: IRepository

    async def sign_up(self, u: UserRegister, agent: str, redis: RedisSession) -> Session:
        async with self.Tx.begin() as repo:
            if await repo.User.get_user(u):
                raise CustomHTTPException(status_code=409, detail=_("User already exists"))

            u.password = Password.hash_password(u.password)

            if not (user_id := await repo.User.add_user(u)):
                raise CustomHTTPException(status_code=501, detail=_("Error adding user"))

        session: str = f"{u.password}.{user_id}.{uuid.uuid4()}"

        await redis.add_client_data(session, UserData(id=user_id, agent=agent))

        return Session(session=session)


    async def sign_in(self, u: UserLogin, agent:str, redis: RedisSession) -> Session:
        user = await self.repository.User.get_user(u)
        if user is None:
            raise CustomHTTPException(status_code=400, detail=_("User not found"))

        if not Password.verify(user.password, u.password):
            raise CustomHTTPException(status_code=400, detail=_("Invalid password"))

        session: str = f"{user.password}.{user.id}.{uuid.uuid4()}"

        await redis.add_client_data(session, UserData(id=user.id, agent=agent))

        return Session(session=session)


    async def del_user(self, user_id : int) -> None:
        return await self.repository.User.del_user(user_id)
