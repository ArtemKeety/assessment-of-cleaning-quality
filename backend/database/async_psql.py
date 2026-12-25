import asyncpg

from customlogger import get_logger
from configuration import PsqlConfig
from typing import AsyncGenerator, Annotated, Self
from contextlib import asynccontextmanager
from fastapi import Depends, Request


logger = get_logger(__name__)


class DataBase:
    __slots__ = ("__pool",)

    def __init__(self, config: PsqlConfig) -> None:
        self.__pool: asyncpg.Pool = asyncpg.create_pool(
            host=config.host,
            port=config.port,
            user=config.user,
            password=config.password,
            database=config.database,
            timeout=config.timeout,
            max_size=config.max_size,
            min_size=config.min_size,
        )

    async def __aenter__(self) -> Self:
        try:
            await self.__pool
        except BaseException as exc:
            await self.__pool.close()
            raise RuntimeError("Error with connect to db") from exc
        logger.info("Connected to database")
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.__pool.close()
        logger.info("Disconnected from database")

    @classmethod
    async def ainit(cls, config: PsqlConfig) -> Self:
        obj = cls(config)
        await obj.__pool
        logger.info("Connected to database")
        return obj

    async def disconnect(self):
        await self.__pool.close()
        logger.info("Disconnected from database")

    @asynccontextmanager
    async def session(self) -> AsyncGenerator[asyncpg.Connection, None]:
        async with self.__pool.acquire() as conn:
            yield conn


async def get_session(r: Request):
    async with r.app.state.db_pool.session() as session:
        yield session


PostgresSession = Annotated[asyncpg.Connection, Depends(get_session)]
