import asyncio
import bisect
import copy

from fastapi import BackgroundTasks, Request

from src.app.core.constants import ANCHOR_SECONDS, exchange_mapping
from src.app.core.enums import Indicators
from src.app.core.resource import Resources
from src.app.core.utilities.data_helper import (
    accumulate_anchor,
    aggregate_non_nested_data,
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


def compute_net_position(entry, current):
    return {"netLongs": entry["netLongs"], "netShorts": entry["netShorts"]}


def compute_long_short_delta(entry, current):
    delta = entry["netLongs"] - entry["netShorts"]
    return {"netLongShortDelta": delta}


async def get_data(request: Request, params, background_tasks: BackgroundTasks, resources: Resources):
    outer_keys = ["netLongs", "netShorts"]
    field_mapper = {"netLongs": ("$sum", 0), "netShorts": ("$sum", 1)}
    args = construct_args(params, field_mapper, Indicators.GLB_NLS.value)
    open_time = args["startTime"]

    if request.scope["path"] in {"/v2/netLongShort", "/v2/netLongShortDelta"} and (params.advanceFilter.value != "none" and params.advanceFilter.value in {"anchor_1h", "anchor_4h", "anchor_1d"}):
        period_seconds = ANCHOR_SECONDS[params.advanceFilter.value]
        last_anchor_time = open_time - (open_time % period_seconds)
        args["startTime"] = last_anchor_time

    # Fetch from Redis
    redis_promise = [get_redis_data({**args, "exchange": exchange, "symbol": get_symbol(args["exchange"], params.coin)}, resources.redis) for exchange in params.exchange]
    redis_datas = await asyncio.gather(*redis_promise)

    # fetching the missing data from db
    db_data_promise = []
    for index, redis_data in enumerate(redis_datas):
        args["exchange"] = params.exchange[index]
        args["symbol"] = get_symbol(params.exchange[index], params.coin)
        db_start_date = find_first_missing_date(redis_data, args)
        db_data_promise.append(get_db_data({**args}, db_start_date, resources))
    db_datas = await asyncio.gather(*db_data_promise)

    # updating redis with new db data
    for index, db_data in enumerate(db_datas):
        args["exchange"] = params.exchange[index]
        background_tasks.add_task(populate_redis, {**args, "exchange": params.exchange[index], "symbol": get_symbol(params.exchange[index], params.coin)}, copy.deepcopy(db_data), resources.redis)

    # Merge and aggregate data
    merged_data = [normalize_response(merge_db_redis_data(rd, db)) for rd, db in zip(redis_datas, db_datas)]
    agg_data = aggregate_non_nested_data(merged_data, outer_keys, args)

    if request.scope["path"] == "/v2/netLongShortDelta":
        if params.advanceFilter.value != "none" and (params.advanceFilter.value in {"anchor_1h", "anchor_4h", "anchor_1d"}):
            agg_data = accumulate_anchor(
                agg_data, anchor_period=params.advanceFilter.value, compute_delta_fn=compute_long_short_delta, output_keys=["netLongShortDelta"], remove_keys=["netLongs", "netShorts"]
            )
            del agg_data[: bisect.bisect_left(agg_data, open_time, key=lambda entry: entry["openDate"])]
        else:
            for data in agg_data:
                data["netLongShortDelta"] = data["netLongs"] - data["netShorts"]

    if request.scope["path"] == "/v2/netLongShort":
        if params.advanceFilter.value != "none" and (params.advanceFilter.value in {"anchor_1h", "anchor_4h", "anchor_1d"}):
            agg_data = accumulate_anchor(agg_data, anchor_period=params.advanceFilter.value, compute_delta_fn=compute_net_position, output_keys=["netLongs", "netShorts"])
            del agg_data[: bisect.bisect_left(agg_data, open_time, key=lambda entry: entry["openDate"])]
        else:
            agg_data = aggregate_non_nested_data(merged_data, outer_keys, args)

    background_tasks.add_task(
        logger,
        request,
        {**params.dict(), "exchange": [exchange_mapping.get(e, e) for e in params.exchange]},
        200,
        "Request successful",
    )
    return sanitize_json_response(agg_data, args)
