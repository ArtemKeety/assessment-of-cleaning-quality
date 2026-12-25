import os
import redis.asyncio as redis
from fastapi import FastAPI
from customlogger import get_logger, setup_logging
from configuration import PsqlConfig
from configuration import RedisConfig
from database.async_redis import RedisDb
from database.async_psql import DataBase
from fastapi_limiter import FastAPILimiter
from contextlib import asynccontextmanager
from internal.middleware import user_address


logger = get_logger(__name__)


class LifeSpan:

    __slots__ = ("__paths", "__db_conf", "__redis_config")

    def __init__(self, *path: str, redis_config: RedisConfig, db_config: PsqlConfig):
        self.__paths = path
        self.__db_conf = db_config
        self.__redis_config = redis_config


    def __create_folder(self):
        for path in self.__paths:
            os.makedirs(path, exist_ok=True)


    @asynccontextmanager
    async def __call__(self, app: FastAPI):
        self.__create_folder()
        setup_logging()
        logger.info("Starting application")
        async with (
            DataBase(self.__db_conf) as db,
            RedisDb(self.__redis_config) as redisDb,
        ):
            app.state.db_pool = db
            app.state.redis_pool = redisDb
            await FastAPILimiter.init(
                redis.from_url(str(self.__redis_config), encoding="utf-8"),
                identifier=user_address
            )
            try:
                yield
            finally:
                await FastAPILimiter.close()
                logger.info("Stopping application")


