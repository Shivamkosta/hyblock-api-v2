# import asyncio
# import logging
#
# import aioredis
#
# from src.app.core.config import settings
#
# # Global cached Redis instances
# cached_redis = None
# cached_auth_redis = None
#
# # Locks to prevent race conditions in async environments
# redis_lock = asyncio.Lock()
# auth_redis_lock = asyncio.Lock()
#
#
# async def create_redis_connection(host: str, password: str = None):
#     """Helper function to create and return a Redis connection.
#     Enables SSL if a password is provided.
#     """
#     try:
#         return await aioredis.create_redis_pool(
#             address=f"redis://{host}:6379",
#             password=password if password else None,
#             ssl=bool(password),  # Enable SSL only if password exists
#         )
#     except Exception as e:
#         logging.error(f"❌ Redis Connection Error ({host}): {e}")
#         return None
#
#
# async def connect_redis():
#     """Establish a connection to the main Redis and cache the client.
#     Uses an async lock to prevent multiple connections.
#     """
#     global cached_redis
#     async with redis_lock:
#         if not cached_redis:
#             cached_redis = await create_redis_connection(settings.redis_host, settings.redis_pass)
#         return cached_redis
#
#
# async def auth_redis():
#     """Establish a connection to the authentication Redis and cache the client.
#     Uses an async lock to prevent multiple connections.
#     """
#     global cached_auth_redis
#     async with auth_redis_lock:
#         if not cached_auth_redis:
#             cached_auth_redis = await create_redis_connection(settings.tools_redis_host, settings.tools_redis_pass)
#         return cached_auth_redis
