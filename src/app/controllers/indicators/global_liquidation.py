import asyncio
import copy

from fastapi import BackgroundTasks, Request

from src.app.core.constants import exchange_mapping
from src.app.core.enums import Indicators
from src.app.core.resource import Resources
from src.app.core.utilities.data_helper import (
    aggregate_exchange_nested_data,
    construct_args,
    find_first_missing_date,
    get_symbol,
    merge_db_redis_data,
    normalize_response,
    sanitize_json_response,
)
from src.app.core.utilities.db_helper import get_db_data
from src.app.core.utilities.logger import logger
from src.app.core.utilities.redis_helper import get_redis_data, populate_redis


async def get_data(request: Request, params, background_tasks: BackgroundTasks, aggregation_fields, resources: Resources):
    field_mapper = {"longLiquidation": ("$sum", 0), "shortLiquidation": ("$sum", 1)}
    outer_keys = params.bucket
    args = construct_args(params, field_mapper, Indicators.GLB_LIQ.value, outer_keys) | {"aggregation_fields": aggregation_fields}

    # Fetch from Redis
    redis_promise = [get_redis_data({**args, "exchange": exchange, "symbol": get_symbol(exchange, params.coin, True)}, resources.redis) for exchange in args["exchanges"]]
    redis_datas = await asyncio.gather(*redis_promise)
    args["path"] = request.scope["path"]

    # fetching the missing data from db
    db_data_promise = []
    for index, redis_data in enumerate(redis_datas):
        args["exchange"] = args["exchanges"][index]
        args["symbol"] = get_symbol(params.exchange[index], params.coin, True)
        db_start_date = find_first_missing_date(redis_data, args)
        db_data_promise.append(get_db_data({**args}, db_start_date, resources))
    db_datas = await asyncio.gather(*db_data_promise)

    # updating redis with new db data
    for db_data in db_datas:
        background_tasks.add_task(populate_redis, args, copy.deepcopy(db_data), resources.redis)

    # Merge and aggregate data
    merged_data = [normalize_response(merge_db_redis_data(rd, db)) for rd, db in zip(redis_datas, db_datas)]

    agg_data = aggregate_exchange_nested_data(merged_data, outer_keys, args)
    if len(agg_data) > args["limit"]:
        agg_data.pop()
    background_tasks.add_task(
        logger,
        request,
        {**params.dict(), "exchange": [exchange_mapping.get(e, e) for e in params.exchange]},
        200,
        "Request successful",
    )
    return sanitize_json_response(agg_data, args)
