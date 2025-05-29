from typing import Literal

from fastapi import HTTPException
from starlette.responses import JSONResponse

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
    "INVALID_TIMESTAMP",
]

StatusCode = Literal[200, 429, 422, 500, 401, 400]


def raise_http_exception(status_code: StatusCode, error_code: ErrorCode, message: str = None):
    """Helper function to raise an HTTPException with a standardized error response.

    Args:
        status_code (StatusCode): HTTP status code (e.g., 400, 422).
        error_code (ErrorCode): A valid error code from the predefined list.
        message (str, optional): A human-readable error message.

    """
    raise HTTPException(
        status_code=status_code,
        detail={
            "error_code": error_code,
            "message": message or f"An error occurred: {error_code}",
        },
    )


def return_json_response(status_code: StatusCode, error_code: ErrorCode, message: str = None):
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
                "message": message or f"An error occurred: {error_code}",
            }
        },
    )
