from typing import Any, Union, cast

from fastapi import BackgroundTasks, FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from starlette.responses import JSONResponse
from typing_extensions import Literal

from src.app.core.config import settings
from src.app.core.utilities.logger import logger
from src.app.core.utilities.logger import logger as sqs_logger

# Define the allowed error codes
ErrorCode = Literal[
    "SUCCESS",
    "TOO_MANY_REQUESTS",
    "INVALID_INPUT",
    "INTERNAL_SERVER_ERROR",
    "INVALID_TOKEN",
    "TOKEN_EXPIRED",
    "MISSING_API_KEY",
    "INVALID_API_KEY",
    "SUBSCRIPTION_EXPIRED",
    "MISSING_PARAMETER",
    "BAD_REQUEST",
    "NOT_FOUND",
]

status_code_map: dict[int, ErrorCode] = {
    400: "BAD_REQUEST",
    401: "INVALID_TOKEN",
    403: "SUBSCRIPTION_EXPIRED",
    404: "NOT_FOUND",
    422: "INVALID_INPUT",
    429: "TOO_MANY_REQUESTS",
    500: "INTERNAL_SERVER_ERROR",
}

StatusCode = Literal[200, 429, 422, 500, 401, 400]


def raise_http_exception(status_code: int, error_code: ErrorCode, message: str = None):
    """Helper function to raise an HTTPException with a standardized error response.

    Args:
        status_code (StatusCode): HTTP status code (e.g., 400, 422).
        error_code (ErrorCode): A valid error code from the predefined list.
        message (str, optional): A human-readable error message.

    """
    message = f"{message}" or f"An error occurred: {error_code}"
    raise HTTPException(
        status_code=status_code,
        detail={
            "error_code": error_code,
            "message": message + f", refer to documentation for more details: {settings.base_url}/api-explorer or {settings.base_url}/doc",
        },
    )


def return_json_response(status_code: int, error_code: ErrorCode, message: str = None):
    """Helper function to raise an HTTPException with a standardized error response.

    Args:
        status_code (StatusCode): HTTP status code (e.g., 400, 422).
        error_code (ErrorCode): A valid error code from the predefined list.
        message (str, optional): A human-readable error message.

    """
    return JSONResponse(
        status_code=status_code,
        content={
            "detail": {
                "error_code": error_code,
                "message": f"{message}" or f"An error occurred: {error_code}" + f", refer to documentation for more details: {settings.base_url}/api-explorer or {settings.base_url}/doc",
            }
        },
    )


async def unified_exception_handler(request: Request, exc: Union[RequestValidationError, HTTPException]):
    """Unified exception handler for both RequestValidationError and HTTPException"""
    status_code = 422
    ERROR_CODE: ErrorCode = "INVALID_INPUT"
    detail = ""
    if isinstance(exc, RequestValidationError):
        # Handle validation errors
        for err in exc.errors():
            if err["type"] == "missing":
                ERROR_CODE = "BAD_REQUEST"
                status_code = 400
                detail += f"{err['loc'][1]} is missing, "
            elif err["type"] == "enum":
                detail += f"{err['loc'][1]} must be in {err['ctx']['expected']}"
            else:
                detail += f"Invalid {err['loc'][1]}, "
    elif isinstance(exc, HTTPException):
        status_code = 400
        ERROR_CODE = "INVALID_INPUT"
        if isinstance(exc.detail, dict):
            error_code = exc.detail.get("error_code")
            message = exc.detail.get("message")
            if error_code in {"BAD_REQUEST"}:
                status_code = 400
                ERROR_CODE = error_code
                detail = message
            elif error_code in {"MISSING_API_KEY"}:
                status_code = 401
                ERROR_CODE = error_code
                detail = message
            elif error_code == "INVALID_INPUT":
                status_code = 422
                ERROR_CODE = error_code
                detail = message
            elif error_code == "TOO_MANY_REQUESTS":
                status_code = 429
                ERROR_CODE = error_code
                detail = message
            elif error_code == "INTERNAL_SERVER_ERROR":
                status_code = 500
                ERROR_CODE = error_code
                detail = message
            else:
                detail = message
        else:
            detail = str(exc.detail)
    await sqs_logger(request, dict(request.query_params), status_code, detail.strip(", "))
    return return_json_response(status_code=status_code, error_code=ERROR_CODE, message=detail.strip(", "))


def init_exception_handlers(app: FastAPI) -> None:
    """Initialize all exception handlers for the FastAPI app"""
    app.add_exception_handler(RequestValidationError, unified_exception_handler)
    app.add_exception_handler(HTTPException, unified_exception_handler)


async def handle_exception(
    request: Request,
    response: Response,
    background_tasks: BackgroundTasks,
    params: Any,
    exc: Exception,
):
    """
    Unified error handler for FastAPI routes.
    Logs the error and raises a standardized HTTPException.
    """
    if isinstance(exc, HTTPException):
        response.status_code = exc.status_code or 500
        error_message = getattr(exc, "detail", None) or str(exc) or "Unexpected error"

        error_code: ErrorCode = cast(
            ErrorCode,
            status_code_map.get(response.status_code, "INTERNAL_SERVER_ERROR"),
        )
    else:
        response.status_code = 500
        error_message = str(exc) or "Internal Server Error"
        error_code: ErrorCode = "INTERNAL_SERVER_ERROR"

    # Log error in background
    background_tasks.add_task(
        logger,
        request,
        params,
        response.status_code,
        error_message,
    )

    # Raise standardized HTTPException
    raise raise_http_exception(
        status_code=response.status_code,
        error_code=error_code,
        message=error_message,
    )
