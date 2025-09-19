import redis.asyncio as redis

from src.app.core.config import settings


class RedisManager:
    """A singleton class to manage the redis client."""

    client: redis.client.Redis | None = None
    auth_client: redis.client.Redis | None = None


redis_manager = RedisManager()


async def startup_redis_client():
    """Create the redis client on startup."""
    if redis_manager.client is None:
        redis_manager.client = redis.Redis(
            host=settings.redis_host,
            port=settings.redis_port,
            password=settings.redis_pass if settings.redis_pass else None,
            ssl=bool(settings.redis_pass),
            decode_responses=True,
        )


async def shutdown_redis_client():
    """Close the redis client on shutdown."""
    if redis_manager.client:
        await redis_manager.client.close()
        redis_manager.client = None


def get_redis_client() -> redis.client.Redis:
    """Dependency to get the redis instance."""
    if redis_manager.client is None:
        raise Exception("redis client not initialized. Make sure to run startup event.")
    return redis_manager.client
