from asyncpg import Connection
from .postgres import Repository
from .interface_repo import IRepository
from contextlib import asynccontextmanager
from utils.isolation_lvl import IsolationLvl


class TxManager:

    __slots__ = ('_conn', )

    def __init__(self, con: Connection):
        self._conn: Connection = con

    @asynccontextmanager
    async def begin(self, lvl:IsolationLvl= IsolationLvl.read_committed)-> IRepository:
        async with self._conn.transaction(isolation=lvl):
            yield Repository(self._conn)

