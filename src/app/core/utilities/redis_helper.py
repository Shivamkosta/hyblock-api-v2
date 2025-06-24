import traceback
from typing import Any

import redis.asyncio as redis_client
from dateutil.parser import isoparse
from orjson import orjson

from src.app.core.logger import log_error


def get_redis_key(args):
    return f"{args.get('indicator')}:{args.get('exchange')}:{args.get('symbol')}:{args.get('timeframe')}".upper()


async def populate_redis(args, data, redis: redis_client.client.Redis) -> None:
    """
    try:
        key = get_redis_key(args)
        cache_data = []
        for d in data:
            cache_data.append(d["_id"].timestamp() * 1000)
            cache_data.append(orjson.dumps(d))
        if cache_data:
            await redis.zadd(key, *cache_data)
    except Exception as e:
        log_error(f"Error occurred: {e}\n{traceback.format_exc()}")
    """
    pass  # Placeholder to prevent syntax errors


def format_redis_data(data):
    for ind, value in enumerate(data):
        data[ind] = orjson.loads(value)
        data[ind]["_id"] = isoparse(data[ind]["_id"])
    return data


async def get_redis_data(args, redis: redis_client.client.Redis) -> Any | None:
    try:
        key = get_redis_key(args)
        redisdata = await redis.zrangebyscore(
            key,
            int(args["startTime"] * 1000),
            int(args["endTime"] * 1000),
        )
        return format_redis_data(redisdata)
    except Exception as e:
        log_error(f"Error occurred: {e}\n{traceback.format_exc()}")
        return []
