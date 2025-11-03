import traceback

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from src.app.core.logger import log_error
from src.app.core.redis1 import get_redis_client
from src.app.core.utilities.exception_helper import return_json_response
from src.app.core.utilities.logger import logger as sqs_logger


class BurstLimitMiddleware(BaseHTTPMiddleware):
    def __init__(
        self,
        app,
        burst_limit: int = 30000,
        excluded_paths: set = None,
    ):
        super().__init__(app)
        self.burst_limit = burst_limit
        self.excluded_paths = excluded_paths or set()

        # Lua script for atomic increment with limit check
        self.increment_script = """
            local key = KEYS[1]
            local limit = tonumber(ARGV[1])
            local ttl = tonumber(ARGV[2])
            local current = tonumber(redis.call('GET', key) or '0')
            if current >= limit then
                return {current, 0}  -- return current count and failure flag
            end
            if current == 0 then
                -- key does not exist, set with TTL
                redis.call('SET', key, 1, 'EX', ttl)
                return {1, 1}  -- new count, success
            else
                -- key exists, just increment
                local new_count = redis.call('INCR', key)
                return {new_count, 1}  -- new count, success
            end
        """

        # Lua script for atomic decrement with non-negative check
        self.decrement_script = """
            local key = KEYS[1]
            local current = tonumber(redis.call('GET', key) or '0')
            if current > 0 then
                return redis.call('DECR', key)
            else
                return 0
            end
        """

    async def dispatch(self, request: Request, call_next):
        try:
            if request.url.path in self.excluded_paths:
                return await call_next(request)

            user_key = request.state.user.get("api_key")
            redis = get_redis_client()
            concurrent_key = f"burst_limit:concurrent:{user_key}"

            try:
                result = await redis.eval(
                    self.increment_script,
                    1,  # number of keys
                    concurrent_key,  # key
                    str(self.burst_limit),  # limit
                    "300",  # TTL in seconds (5 minutes)
                )

                current_count, success = result[0], result[1]
                if not success:
                    await sqs_logger(request, dict(request.query_params), 429, f"Too many concurrent requests (limit: {self.burst_limit})")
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
                            "X-Concurrent-Requests": str(current_count),
                            "Retry-After": "1",
                        },
                    )

            except Exception as e:
                log_error(f"Failed to increment burst counter: {e}")
                await sqs_logger(request, dict(request.query_params), 429, "Too many concurrent requests")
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

            # Process the request and ensure decrement happens regardless of outcome
            response = None
            exception_occurred = None

            try:
                response = await call_next(request)
                return response
            except Exception as e:
                exception_occurred = e
                log_error(f"Request processing failed: {e}")
                # Create error response
                response = return_json_response(
                    status_code=500,
                    error_code="INTERNAL_SERVER_ERROR",
                    message="Something went wrong!",
                )
                return response
            finally:
                # Always decrement the counter using atomic Lua script
                try:
                    await redis.eval(self.decrement_script, 1, concurrent_key)
                except Exception as e:
                    log_error(f"Failed to decrement burst counter: {e}")

                if exception_occurred:
                    raise exception_occurred

        except Exception as e:
            log_error(f"BurstLimitMiddleware error: {e}\n{traceback.format_exc()}")
            return return_json_response(
                status_code=500,
                error_code="INTERNAL_SERVER_ERROR",
                message="Something went wrong!",
            )
