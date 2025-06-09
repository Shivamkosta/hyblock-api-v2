import re

from fastapi.openapi.utils import get_openapi
from pydantic import BaseModel

from src.app.core.config import settings
from src.app.core.utilities.catalog_loader import CatalogLoader
from src.app.core.utilities.data_helper import get_default_exchanges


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
        split_path = path.split("/", 2)
        if split_path[2] in CatalogLoader.get_endpoint_names():
            index = next((i for i, d in enumerate(methods.get("get", {}).get("parameters")) if d["name"] == "exchange"), -1)
            if index != -1:
                exchanges = get_default_exchanges(split_path[2])
                exchanges = re.sub(r"\bbinance\b", "binancestable", exchanges)
                exchanges = re.sub(r"\bbybit\b", "bybitcoinmargin", exchanges)
                if methods.get("get", {}).get("parameters")[index]["schema"].get("default") is not None:
                    methods.get("get", {}).get("parameters")[index]["schema"]["default"] = exchanges
        for method in methods:
            if "responses" in openapi_schema["paths"][path][method]:
                openapi_schema["paths"][path][method]["responses"].update(global_responses)

    app.openapi_schema = openapi_schema
    app.openapi_schema["info"]["description"] = (
        app.openapi_schema["info"]["description"]
        .replace("{amazon_auth_url}", settings.amazon_auth_url)
        .replace("{base_url}", settings.base_url)
        .replace("{site_url}", settings.base_url.replace("api.", "").replace("/v2", ""))
    )

    return openapi_schema
