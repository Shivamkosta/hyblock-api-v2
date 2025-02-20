import logging
import traceback
from datetime import datetime
from typing import Any

from dateutil.parser import isoparse
from orjson import orjson

from src.app.core.logger import log_error
from src.app.core.redis import connect_redis


def get_redis_key(args):
    return f"{args.get('indicator')}:{args.get('exchange')}:{args.get('symbol')}:{args.get('timeframe')}".upper()

def cls_default(obj):
    if isinstance(obj, datetime):
        return obj.isoformat() + "Z"  # Append 'Z' for UTC format
    raise TypeError

async def populate_redis(args, data) -> None:
    try:
        redis = await connect_redis()
        key = get_redis_key(args)
        cache_data = []
        for d in data:
            cache_data.append(d['_id'].timestamp()*1000)
            cache_data.append(orjson.dumps(d))
        if cache_data:
            await redis.zadd(key, *cache_data)
    except Exception as e:
        log_error(f'Error occurred: {e}\n{traceback.format_exc()}')

def format_redis_data(data):
    for ind, value in enumerate(data):
        data[ind] = orjson.loads(value)
        data[ind]['_id'] = isoparse(data[ind]['_id'])
    return data

async def get_redis_data(args) -> Any | None:
    try:
        redis = await connect_redis()
        key = get_redis_key(args)
        redisdata = await redis.zrangebyscore(key, int(args['timelist'][0]*1000), int(args['timelist'][-1]*1000))
        return format_redis_data(redisdata)
    except Exception as e:
        log_error(f'Error occurred: {e}\n{traceback.format_exc()}')
        return []
