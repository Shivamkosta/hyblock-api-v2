import traceback
from typing import Dict
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from src.app.core.logger import log_error
from src.app.core.redis1 import get_auth_redis_client
from src.app.core.utilities.exception_helper import return_json_response


class BurstLimitMiddleware(BaseHTTPMiddleware):
    def __init__(
        self,
        app,
        burst_limit: int = 10,
        excluded_paths: set = None,
    ):
        super().__init__(app)
        self.burst_limit = burst_limit
        self.excluded_paths = excluded_paths or set()

    async def dispatch(self, request: Request, call_next):
        try:
            if request.url.path in self.excluded_paths:
                return await call_next(request)

            user_key = request.state.user.get("api_key")
            redis = get_auth_redis_client()

            concurrent_key = f"burst_limit:concurrent:{user_key}"

            # redis transactions for atomic operations
            async with redis.pipeline() as pipe:
                try:
                    pipe.watch(concurrent_key)
                    current = await redis.get(concurrent_key)
                    current = int(current) if current else 0
                    print("current", current)
                    if current >= self.burst_limit:
                        return JSONResponse(
                            status_code=429,
                            content={
                                "detail": {
                                    "error_code": "BURST_LIMIT_EXCEEDED",
                                    "message": f"Too many concurrent requests (limit: {self.burst_limit})",
                                }
                            },
                            headers={
                                "X-Burst-Limit": str(self.burst_limit),
                                "X-Concurrent-Requests": str(current),
                                "Retry-After": "1",
                            },
                        )

                    pipe.multi()
                    pipe.incr(concurrent_key)
                    pipe.expire(concurrent_key, 300)
                    await pipe.execute()
                except Exception:
                    # If transaction fails, reject request
                    return JSONResponse(
                        status_code=429,
                        content={
                            "detail": {
                                "error_code": "BURST_LIMIT_EXCEEDED",
                                "message": "Too many concurrent requests",
                            }
                        },
                        headers={
                            "X-Burst-Limit": str(self.burst_limit),
                            "Retry-After": "1",
                        },
                    )

            try:
                response = await call_next(request)
                return response
            finally:
                # Decrement counter after response or error
                try:
                    await redis.decr(concurrent_key)
                except Exception as e:
                    log_error(f"Failed to decrement burst counter: {e}")
        except Exception as e:
            log_error(f"BurstLimitMiddleware error: {e}\n{traceback.format_exc()}")
            return return_json_response(
                status_code=500,
                error_code="INTERNAL_SERVER_ERROR",
                message="Something went wrong!",
            )
