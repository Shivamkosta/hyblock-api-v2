import time
import traceback

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from src.app.core.logger import log_error
from src.app.core.redis1 import get_redis_client
from src.app.core.utilities.exception_helper import return_json_response
from src.app.core.utilities.logger import logger as sqs_logger


async def get_ttl_and_value(key: str, redis_client):
    async with redis_client.pipeline() as pipeline:
        pipeline.ttl(key)
        pipeline.get(key)
        ttl, value = await pipeline.execute()
        return ttl, value


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(
        self,
        app,
        limit: int = 180000,
        window: int = 60,
        excluded_paths: set = None,
    ):
        """:param app: FastAPI instance
        :param limit: Max requests per time window
        :param window: Time window in seconds
        :param excluded_paths: set Paths to be excluded
        """
        super().__init__(app)
        self.limit = limit
        self.window = window
        self.excluded_paths = excluded_paths or set()

    async def dispatch(self, request: Request, call_next):
        try:
            # exclude paths
            if request.url.path in self.excluded_paths:
                return await call_next(request)

            redis = get_redis_client()
            key = f"rate_limit:{request.state.user['api_key']}"
            ttl, count = await get_ttl_and_value(key, redis)
            reset_time = int(time.time()) + (ttl if ttl > 0 else self.window)
            remaining = self.limit - int(count) if count else self.limit
            if count is None:
                await redis.setex(key, self.window, 1)
            else:
                count = int(count)
                if count >= self.limit:
                    await sqs_logger(request, dict(request.query_params), 429, "Too many requests")
                    return JSONResponse(
                        status_code=429,
                        content={
                            "detail": {
                                "error_code": "TOO_MANY_REQUESTS",
                                "message": "Too many requests",
                            }
                        },
                        headers={
                            "X-RateLimit-Limit": str(self.limit),
                            "X-RateLimit-Remaining": "0",
                            "X-RateLimit-Reset": str(reset_time),
                        },
                    )
                # await redis.incr(key)
                async with redis.pipeline() as pipeline:
                    pipeline.incr(key)
                    pipeline.expire(key, ttl if ttl > 0 else self.window)
                    await pipeline.execute()

            response = await call_next(request)

            # Add rate limit headers
            response.headers["X-RateLimit-Limit"] = str(self.limit)
            response.headers["X-RateLimit-Remaining"] = str(remaining - 1)
            response.headers["X-RateLimit-Reset"] = str(reset_time)

            return response
        except Exception as e:
            log_error(f"Unexpected error: {e}\n{traceback.format_exc()}")
            return return_json_response(
                status_code=500,
                error_code="INTERNAL_SERVER_ERROR",
                message="Something went wrong!",
            )
