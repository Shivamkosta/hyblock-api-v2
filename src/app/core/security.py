from fastapi.openapi.utils import get_openapi

from src.app.core.config import settings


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

    app.openapi_schema = openapi_schema
    return openapi_schema
