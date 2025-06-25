from typing import Annotated

import redis.asyncio as redis_client
from fastapi.params import Depends
from motor.motor_asyncio import AsyncIOMotorClient

from src.app.core.database1 import get_db_client
from src.app.core.redis1 import get_auth_redis_client, get_redis_client


class Resources:
    mongo = None
    redis = None
    auth_redis = None

    def __init__(self, mongo: AsyncIOMotorClient, redis: redis_client.client.Redis, auth_redis: redis_client.client.Redis):
        self.mongo = mongo
        self.redis = redis
        self.auth_redis = auth_redis


def get_resources(
    mongo: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    redis: Annotated[redis_client.client.Redis, Depends(get_redis_client)],
    auth_redis: Annotated[redis_client.client.Redis, Depends(get_auth_redis_client)],
) -> Resources:
    return Resources(mongo, redis, auth_redis)
