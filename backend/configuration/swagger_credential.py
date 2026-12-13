import os

from . import env as _env  # noqa: F401


class SwaggerCredential:
    login: str = os.environ["SWAGGER_LOGIN"]
    password: str = os.environ["SWAGGER_PASSWORD"]
