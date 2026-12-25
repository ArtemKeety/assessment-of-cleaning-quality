import orjson
import redis.asyncio as redis
from customlogger import get_logger
from internal.models import UserData
from fastapi import Request, Depends
from typing import Optional, Annotated, Self
from configuration import LIFE_TIME, RedisConfig


logger = get_logger(__name__)



class RedisDb:

    __slots__ = ('__client', )

    def __init__(self, config: RedisConfig):
        self.__client = redis.Redis(
            host=config.host,
            port=config.port,
            db=config.db,
            decode_responses=config.decode_responses,
            max_connections=config.max_connections,
        )

    @property
    def client(self)-> redis.Redis:
        return self.__client

    async def __aenter__(self) -> Self:
        await self.ping()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.disconnect()

    async def add_client_data(self, key: str, value: UserData, exp: int = LIFE_TIME):
        await self.__client.set(key, orjson.dumps(value), ex=exp)

    async def new_expire(self, key: str, exp: int = LIFE_TIME):
        await self.__client.expire(key, time=exp)

    async def delete(self, key: str):
        await self.__client.delete(key)

    async def get_client_data(self, key: str) -> Optional[UserData]:
        res = await self.__client.get(key)
        if res is None:
            return None
        return orjson.loads(res)

    async def ping(self):
        await self.__client.ping()
        logger.info("Redis connected")

    async def disconnect(self) -> None:
        await self.__client.close()
        logger.info("Redis disconnected")

    @staticmethod
    async def from_request_conn(request: Request) -> 'RedisDb':
        return request.app.state.redis_pool



RedisSession = Annotated[RedisDb, Depends(RedisDb.from_request_conn)]