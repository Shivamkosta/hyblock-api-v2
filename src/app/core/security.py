import re

from fastapi.openapi.utils import get_openapi
from pydantic import BaseModel

from src.app.core.config import settings
from src.app.core.utilities.catalog_loader import CatalogLoader
from src.app.core.utilities.data_helper import get_default_exchanges


# Define schemas for different error responses
class ErrorDetail(BaseModel):
    error_code: str
    message: str


class ErrorResponse(BaseModel):
    detail: ErrorDetail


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
    openapi_schema["components"]["schemas"].update({
        "ErrorDetail": {
            "type": "object",
            "properties": {
                "error_code": {"type": "string"},
                "message": {"type": "string"}
            },
            "required": ["error_code", "message"]
        },
        "ErrorResponse": {
            "type": "object",
            "properties": {
                "detail": {"$ref": "#/components/schemas/ErrorDetail"}
            },
            "required": ["detail"]
        }
    })
    # Define detailed global responses
    global_responses = {
        "400": {
            "description": "Bad Request – invalid or missing input",
            "content": {
                "application/json": {
                    "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                    "example": {"detail": {"error_code": "BAD_REQUEST", "message": "endpoint_name is missing"}}
                }
            }
        },
        "401": {
            "description": "Authentication error. Possible codes:\n"
                           "- INVALID_API_KEY: Unauthorized: Invalid API key\n"
                           "- TOKEN_EXPIRED: Unauthorized: Token expired\n"
                           "- MISSING_API_KEY: Unauthorized: Missing api key\n"
                           "- INVALID_TOKEN: Unauthorized: Invalid token",
            "content": {
                "application/json": {
                    "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                    "example": {"detail": {"error_code": "TOKEN_EXPIRED", "message": "Unauthorized: Token expired"}}
                }
            }
        },
        "403": {
            "description": "Forbidden – User not authorized",
            "content": {
                "application/json": {
                    "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                    "example": {"detail": {"error_code": "SUBSCRIPTION_EXPIRED", "message": "Unauthorized: Your subscription has expired. Please upgrade or renew."}}
                }
            }
        },
        "422": {
            "description": "Invalid input format",
            "content": {
                "application/json": {
                    "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                    "example": {"detail": {"error_code": "INVALID_INPUT", "message": "Invalid coin: btcsd."}}
                }
            }
        },
        "429": {
            "description": "Too many requests",
            "content": {
                "application/json": {
                    "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                    "example": {"detail": {"error_code": "TOO_MANY_REQUESTS", "message": "Too many requests!"}}
                }
            }
        },
        "500": {
            "description": "Internal Server Error",
            "content": {
                "application/json": {
                    "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                    "example": {"detail": {"error_code": "INTERNAL_SERVER_ERROR", "message": "Internal Server Error"}}
                }
            }
        }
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
                exchanges = re.sub(r"\barkham\b", "arkhamstable", exchanges)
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
