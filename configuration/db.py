import os
from .base import MAX_CONNECTIONS, MIN_CONNECTIONS, TIMEOUT
from dotenv import load_dotenv

load_dotenv()

class PsqlConfig:
    host = os.getenv('PSQL_HOST')
    port = int(os.getenv('PSQL_PORT'))
    user = os.getenv('PSQL_USER')
    password = os.getenv('PSQL_PASS')
    database = os.getenv('PSQL_BD_NAME')
    timeout = TIMEOUT
    max_size = MAX_CONNECTIONS
    min_size = MIN_CONNECTIONS

    def __str__(self):
        return f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{self.database}"


class RedisConfig:
    host = os.getenv('REDIS_HOST')
    port = int(os.getenv('REDIS_PORT'))
    db = int(os.getenv('REDIS_DB_NUMBER'))
    decode_responses = False
    max_connections = MAX_CONNECTIONS

    def __str__(self) -> str:
        return f"redis://{self.host}:{self.port}/{self.db}"

