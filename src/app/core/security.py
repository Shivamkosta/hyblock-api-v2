import json

from fastapi.openapi.utils import get_openapi
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from src.app.core.config import settings
from src.app.core.utilities.catalog_loader import CatalogLoader
from src.app.core.utilities.data_helper import get_default_exchanges, replace_exchange_aliases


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
    # Add the equivalent of host + basePath
    openapi_schema["servers"] = [{"url": settings.base_url}]
    openapi_schema["components"]["schemas"].update(
        {
            "ErrorDetail": {"type": "object", "properties": {"error_code": {"type": "string"}, "message": {"type": "string"}}, "required": ["error_code", "message"]},
            "ErrorResponse": {"type": "object", "properties": {"detail": {"$ref": "#/components/schemas/ErrorDetail"}}, "required": ["detail"]},
        }
    )
    # Define detailed global responses
    global_responses = {
        "400": {
            "description": "Bad Request – invalid or missing input",
            "content": {"application/json": {"schema": {"$ref": "#/components/schemas/ErrorResponse"}, "example": {"detail": {"error_code": "BAD_REQUEST", "message": "endpointName is missing"}}}},
        },
        "401": {
            "description": "Authentication failed. Possible reasons:\n"
            "- INVALID_API_KEY: Provided API key is invalid\n"
            "- TOKEN_EXPIRED: Bearer token has expired\n"
            "- MISSING_API_KEY: API key not provided\n"
            "- INVALID_TOKEN: Bearer token is invalid",
            "content": {
                "application/json": {"schema": {"$ref": "#/components/schemas/ErrorResponse"}, "example": {"detail": {"error_code": "TOKEN_EXPIRED", "message": "Unauthorized: Token expired"}}}
            },
        },
        "403": {
            "description": "Forbidden – User not authorized",
            "content": {
                "application/json": {
                    "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                    "example": {"detail": {"error_code": "SUBSCRIPTION_EXPIRED", "message": "Unauthorized: Your subscription has expired. Please upgrade or renew."}},
                }
            },
        },
        "422": {
            "description": "Invalid input format",
            "content": {"application/json": {"schema": {"$ref": "#/components/schemas/ErrorResponse"}, "example": {"detail": {"error_code": "INVALID_INPUT", "message": "Invalid coin: btcsd."}}}},
        },
        "429": {
            "description": "Too many requests",
            "content": {"application/json": {"schema": {"$ref": "#/components/schemas/ErrorResponse"}, "example": {"detail": {"error_code": "TOO_MANY_REQUESTS", "message": "Too many requests!"}}}},
        },
        "500": {
            "description": "Internal Server Error",
            "content": {
                "application/json": {"schema": {"$ref": "#/components/schemas/ErrorResponse"}, "example": {"detail": {"error_code": "INTERNAL_SERVER_ERROR", "message": "Internal Server Error"}}}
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

    # Removing /v2 from open api specifications
    updated_paths = {}
    for path, methods in openapi_schema["paths"].items():
        new_path = path[3:] if path.startswith("/v2/") else path
        updated_paths[new_path] = methods
    openapi_schema["paths"] = updated_paths

    # Apply global responses to every endpoint
    for path, methods in openapi_schema["paths"].items():
        split_path = path.split("/", 1)
        if split_path[1] in CatalogLoader.get_endpoint_names():
            index = next((i for i, d in enumerate(methods.get("get", {}).get("parameters")) if d["name"] == "exchange"), -1)
            if index != -1:
                exchanges = get_default_exchanges(split_path[1])
                exchanges = replace_exchange_aliases(exchanges)
                if methods.get("get", {}).get("parameters")[index]["schema"].get("default") is not None:
                    methods.get("get", {}).get("parameters")[index]["schema"]["default"] = exchanges

                schemaKey = f"{split_path[1]}Response"
                schemaKey = f"{schemaKey[0].upper()}{schemaKey[1:]}"
                currentMetaData = openapi_schema["components"].get("schemas", {}).get(schemaKey, {}).get("example", {}).get("metadata", None)
                if currentMetaData and "exchanges" in currentMetaData and methods.get("get", {}).get("parameters")[index]["schema"].get("default") is not None:
                    currentMetaData["exchanges"] = [item.strip() for item in exchanges.split(",")]

        for method in methods:
            method_data = openapi_schema["paths"][path][method]
            if "responses" in method_data:
                method_data["responses"].update(global_responses)
            if "parameters" in method_data:
                for param in method_data["parameters"]:
                    schema = param.get("schema")
                    if schema:
                        if "title" in schema:
                            del schema["title"]
                        if param.get("required") != True and "anyOf" in schema:
                            filtered_con = [item for item in schema["anyOf"] if item.get("type") != "null"]
                            schema["anyOf"] = filtered_con

    # ✅ Sort query parameters alphabetically in Swagger UI
    # for path, methods in openapi_schema["paths"].items():
    #     for method, method_data in methods.items():
    #         if "parameters" in method_data:
    #             method_data["parameters"].sort(key=lambda p: p.get("name", ""))

    """
      Moves all schemas from components.schemas to internal_schemas,
      updates all $ref paths from "#/components/schemas" to "#/internal_schemas",
      and then keeps only schemas whose names end with "Response" (excluding "ErrorResponse")
      in components.schemas. This ensures non-response schemas are hidden from the UI.
    """
    openapi_schema_stringified = json.dumps(openapi_schema, separators=(",", ":"))
    openapi_schema_stringified = openapi_schema_stringified.replace("#/components/schemas", "#/internal_schemas")
    openapi_schema = json.loads(openapi_schema_stringified)
    openapi_schema["internal_schemas"] = openapi_schema["components"]["schemas"]

    all_schemas = openapi_schema["components"]["schemas"]
    response_schemas = {k: v for k, v in all_schemas.items() if k.endswith("Response") and k != "ErrorResponse"}

    openapi_schema["components"]["schemas"] = response_schemas

    app.openapi_schema = openapi_schema
    app.openapi_schema["info"]["description"] = (
        app.openapi_schema["info"]["description"]
        .replace("{amazon_auth_url}", settings.amazon_auth_url)
        .replace("{base_url}", settings.base_url)
        .replace("{site_url}", settings.base_url.replace("api.", "").replace("/v2", ""))
    )
    return openapi_schema


def get_custom_redoc_ui_html(openapi_url: str, title: str, redoc_favicon_url: str) -> HTMLResponse:
    html = f"""
    <!DOCTYPE html>
    <html>
      <head>
        <title>{title}</title>
        <link rel="icon" href="{redoc_favicon_url}"/>
        <meta charset="utf-8"/>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style> body {{ margin: 0; padding: 0; }} </style>
      </head>
      <body>
        <redoc></redoc>
        <script src="https://cdn.jsdelivr.net/npm/redoc@2/bundles/redoc.standalone.js"></script>
        <script>
          Redoc.init("{openapi_url}", {{
            jsonSampleExpandLevel: "all",
          }}, document.querySelector("redoc"));
        </script>
      </body>
    </html>
    """
    return HTMLResponse(content=html)
