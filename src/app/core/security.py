from fastapi.openapi.utils import get_openapi
from pydantic import BaseModel

from src.app.core.config import settings


# Define schemas for different error responses
class ErrorResponse(BaseModel):
    detail: str


def custom_openapi(app):
    """Customize OpenAPI schema with authentication mechanisms."""
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )

    # Define detailed global responses
    global_responses = {
        "422": {
            "description": "Unprocessable Entity",
            "content": {
                "application/json": {
                    "schema": ErrorResponse.model_json_schema(),
                    "example": {"detail": "Invalid request params"},
                }
            },
        },
        "429": {
            "description": "Too many request",
            "content": {
                "application/json": {
                    "schema": ErrorResponse.model_json_schema(),
                    "example": {"detail": "Too many request"},
                }
            },
        },
        "500": {
            "description": "Internal Server Error",
            "content": {
                "application/json": {
                    "schema": ErrorResponse.model_json_schema(),
                    "example": {"detail": "Something went wrong!"},
                }
            },
        },
    }
    openapi_schema["components"]["securitySchemes"] = {
        "OAuth2ClientCredentials": {
            "type": "oauth2",
            "flows": {
                "clientCredentials": {
                    "tokenUrl": settings.auth_token_url,
                    "scopes": {},
                }
            },
        },
        "ApiKeyAuth": {
            "type": "apiKey",
            "in": "header",
            "name": "x-api-key",
        },
    }
    openapi_schema["security"] = [
        {"OAuth2ClientCredentials": []},
        {"ApiKeyAuth": []},
    ]

    # Apply global responses to every endpoint
    for path, methods in openapi_schema["paths"].items():
        for method in methods.keys():
            if "responses" in openapi_schema["paths"][path][method]:
                openapi_schema["paths"][path][method]["responses"].update(
                    global_responses
                )

    app.openapi_schema = openapi_schema
    return openapi_schema
