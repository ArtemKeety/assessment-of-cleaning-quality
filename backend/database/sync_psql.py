from contextlib import contextmanager

import psycopg2

from configuration import PsqlConfig
from customlogger import get_logger


logger = get_logger(__name__)


class SyncPsql:

    __slots__ = ("__conn", "__cursor")

    def __init__(self):
        self.__conn = psycopg2.connect(
            database=PsqlConfig.database,
            user=PsqlConfig.user,
            password=PsqlConfig.password,
            host=PsqlConfig.host,
            port=PsqlConfig.port,
        )
        self.__cursor = self.__conn.cursor()

    @property
    def cursor(self)-> psycopg2.extensions.cursor:
        return self.__cursor

    def __enter__(self)-> psycopg2.extensions.cursor:
        return self.__cursor

    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            if exc_type is None:
                self.__conn.commit()
            else:
                logger.error(
                    "Database transaction rolled back: %s: %s",
                    exc_type.__name__,
                    exc_val,
                    exc_info=(exc_type, exc_val, exc_tb),
                )
                self.__conn.rollback()
        finally:
            self.__cursor.close()
            self.__conn.close()

    def close(self):
        self.__cursor.close()
        self.__conn.close()

    def commit(self):
        self.__conn.commit()

    def rollback(self):
        self.__conn.rollback()
