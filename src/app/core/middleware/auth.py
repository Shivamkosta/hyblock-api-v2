import asyncio

import jwt
import orjson
from aiohttp import ClientSession
from fastapi import HTTPException, Request
from jwt.algorithms import RSAAlgorithm
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError
from starlette.middleware.base import BaseHTTPMiddleware

from src.app.core.config import settings
from src.app.core.redis1 import get_redis_client
from src.app.core.utilities.auth_helper import get_api_key_info
from src.app.core.utilities.exception_helper import (
    raise_http_exception,
    return_json_response,
)
from src.app.core.utilities.logger import logger as sqs_logger
from src.app.core.utilities.time_helper import get_utc_timestamp, str_to_datetime

# Caching JWKS keys for performance
jwks_cache = None
cache_lock = asyncio.Lock()
JWKS_EXPIRY = 3600


async def fetch_jwks():
    """Fetch JWKS keys from OAuth 2.0 Provider (e.g., Cognito, Auth0)."""
    async with ClientSession() as session, session.get(settings.jwks_url) as response:
        return await response.json()


async def get_cached_jwks():
    """Retrieve JWKS keys, caching them for performance."""
    global jwks_cache
    async with cache_lock:
        # if jwks_cache is None or (jwks_cache["fetched_at"] + JWKS_EXPIRY) < asyncio.get_event_loop().time():
        if jwks_cache is None:
            jwks = await fetch_jwks()
            jwks_cache = {"keys": jwks, "fetched_at": asyncio.get_event_loop().time()}
    return jwks_cache["keys"]


async def validate_api_key(api_key: str, redis_client):
    """Validates an API key using Redis caching for performance optimization."""
    redis_conn = redis_client
    cache_key = f"api_key:{api_key}"

    # Try getting user info from Redis cache
    cached_data = await redis_conn.get(cache_key)
    if cached_data:
        user_info = orjson.loads(cached_data)
    else:
        # Fetch fresh data if not found in cache
        user_info = await get_api_key_info(api_key)
        if user_info["apikey_is_valid"]:
            await redis_conn.setex(cache_key, 60, orjson.dumps(user_info))

    # Validate API key
    if not user_info["apikey_is_valid"]:
        raise_http_exception(status_code=401, error_code="INVALID_API_KEY", message="Unauthorized: Invalid API key")
    # Check subscription expiration
    if str_to_datetime(user_info["valid_till"]).timestamp() <= get_utc_timestamp():
        raise_http_exception(
            status_code=403,
            error_code="SUBSCRIPTION_EXPIRED",
            message="Unauthorized: Your subscription has expired. Please upgrade or renew.",
        )

    return user_info


# async def validate_api_key(api_key):
async def validate_token(token: str):
    # Decode JWT Header to get Key ID (KID)
    header = jwt.get_unverified_header(token)
    kid = header.get("kid")
    if not kid:
        raise InvalidTokenError("Unauthorized: Invalid token")

    # Get JWKS keys (cached)
    jwks = await get_cached_jwks()

    # Find the correct public key
    public_key = None
    for key in jwks["keys"]:
        if key["kid"] == kid:
            public_key = RSAAlgorithm.from_jwk(key)
            break

    if public_key is None:
        raise InvalidTokenError("Unauthorized: Invalid token")

    payload = jwt.decode(token, key=public_key, algorithms=["RS256"])
    return payload


class AuthMiddleware(BaseHTTPMiddleware):
    """Middleware to verify OAuth 2.0 JWT Access Token."""

    def __init__(self, app, excluded_paths: set = None):
        super().__init__(app)
        self.app = app
        self.excluded_paths = excluded_paths or set()

    async def dispatch(self, request: Request, call_next):
        # exclude paths
        if request.url.path in self.excluded_paths:
            return await call_next(request)

        token = request.headers.get("Authorization") or request.headers.get("authorization")
        api_key: str = request.headers.get("x-api-key") or request.headers.get("X-API-KEY")

        if not api_key:
            await sqs_logger(request, dict(request.query_params), 401, "Unauthorized: Missing api key")
            return return_json_response(
                status_code=401,
                error_code="MISSING_API_KEY",
                message="Unauthorized: Missing api key",
            )

        if not token or not token.startswith("Bearer "):
            await sqs_logger(request, dict(request.query_params), 400, "Unauthorized: Missing or invalid token format")
            return return_json_response(
                status_code=400,
                error_code="INVALID_TOKEN",
                message="Unauthorized: Missing or invalid token format",
            )
        token = token.replace("Bearer ", "").strip()

        try:
            # Store user info in request state for route access
            redis = get_redis_client()
            request.state.user = await validate_api_key(api_key, redis)

            # validate OAuth token
            await validate_token(token)

        except ExpiredSignatureError:
            await sqs_logger(request, dict(request.query_params), 401, "Unauthorized: Token expired")
            return return_json_response(
                status_code=401,
                error_code="TOKEN_EXPIRED",
                message="Unauthorized: Token expired",
            )
        except InvalidTokenError:
            await sqs_logger(request, dict(request.query_params), 401, "Unauthorized: Invalid token")
            return return_json_response(
                status_code=401,
                error_code="INVALID_TOKEN",
                message="Unauthorized: Invalid token",
            )
        except HTTPException as e:
            await sqs_logger(request, dict(request.query_params), e.status_code, e.detail.get("message", "An error occurred."))
            return return_json_response(
                status_code=e.status_code,
                error_code=e.detail.get("error_code", "UNKNOWN_ERROR"),
                message=e.detail.get("message", "An error occurred."),
            )
        except Exception:
            return return_json_response(
                status_code=500,
                error_code="INTERNAL_SERVER_ERROR",
                message="Something went wrong!",
            )

        return await call_next(request)
