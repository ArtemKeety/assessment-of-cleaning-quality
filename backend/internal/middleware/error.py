from fastapi_babel import _
from customlogger import get_logger
from pydantic import ValidationError
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse


logger = get_logger(__name__)



class CustomHTTPException(HTTPException):
    def __init__(self, status_code: int = 400, detail=None):
        super().__init__(status_code, detail)


class LimiterException(Exception):
    def __init__(self, detail=None):
        self.detail = detail
        super().__init__(detail)


class ErrorHandler:

    @staticmethod
    def CustomHTTPException(request: Request, exception: HTTPException):
        return JSONResponse(
            status_code=exception.status_code,
            content={"message": exception.detail},
        )

    @staticmethod
    def LimiterException(request: Request, exception: LimiterException):
        return JSONResponse(
            status_code=429,
            content={"message": exception.detail},
        )

    @staticmethod
    def UniqueViolationError(request: Request, exception: Exception):
        return JSONResponse(
            status_code=409,
            content={
                "message": _("Constraint violation"),
                "error": f"{type(exception).__name__}:{exception}"
            }
        )

    @staticmethod
    async def PydenticValidationError(request: Request, exception: ValidationError):
        errors = exception.errors()
        msg = [f"{error.get("loc", [0])[-1]}: {error.get("msg", "")}\n" for error in errors]
        return JSONResponse(
            status_code=400,
            content={"message": msg},
        )

    @staticmethod
    async def ConnectionError(request: Request, exception: ConnectionError):
        logger.error(
            "Connection error on %s %s: %s",
            request.method,
            request.url.path,
            exception,
            exc_info=exception,
        )
        return JSONResponse(
            status_code=500,
            content={
                "message": _("Connection error"),
                "error": f"{type(exception).__name__}:{exception}"
            }
        )

    @staticmethod
    async def Panic(request: Request, exception: Exception):
        logger.error(
            "Unhandled error on %s %s: %s",
            request.method,
            request.url.path,
            exception,
            exc_info=exception,
        )
        return JSONResponse(
            status_code=500,
            content={
                "message": _("An unexpected error has occurred"),
            }
        )



