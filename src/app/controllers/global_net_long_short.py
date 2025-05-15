import asyncio
import bisect
import copy

from fastapi import BackgroundTasks, Request

from src.app.core.constants import ANCHOR_SECONDS
from src.app.core.enums import Indicators
from src.app.core.utilities.data_helper import (
    accumulate_anchor,
    aggregate_non_nested_data,
    construct_args,
    find_first_missing_date,
    get_symbol,
    merge_db_redis_data,
    normalize_response,
)
from src.app.core.utilities.db_helper import get_db_data
from src.app.core.utilities.logger import logger
from src.app.core.utilities.redis_helper import get_redis_data, populate_redis


def accumulate_long_short_delta(data, anchor_period):
    anchor_seconds = {"1h": 3600, "4h": 4 * 3600, "1d": 24 * 3600}
    period_seconds = anchor_seconds[anchor_period]
    cumulate_delta = 0
    last_anchor_time = None

    for idx, entry in enumerate(data):
        open_time = entry["openDate"]
        long_short_delta = entry["netLongs"] - entry["netShorts"]
        # Determine if we need to reset based on the anchor period
        if last_anchor_time is None or (open_time - last_anchor_time) >= period_seconds:
            # Reset cumulate_delta and set the new anchor time
            cumulate_delta = long_short_delta
            last_anchor_time = open_time - (open_time % period_seconds)  # Align to anchor period start
        else:
            # Accumulate the open_interest_delta
            cumulate_delta += long_short_delta

        data[idx]["cumulativeLongShortDelta"] = cumulate_delta

    return data


def accumulate_net_positions(data, anchor_period):
    anchor_seconds = {"1h": 3600, "4h": 4 * 3600, "1d": 24 * 3600}
    period_seconds = anchor_seconds[anchor_period]
    cumulate_netLongs = 0
    cumulate_netShorts = 0
    last_anchor_time = None

    for idx, entry in enumerate(data):
        open_time = entry["openDate"]
        netLongs_val = entry["netLongs"]
        netShorts_val = entry["netShorts"]
        # Determine if we need to reset based on the anchor period
        if last_anchor_time is None or (open_time - last_anchor_time) >= period_seconds:
            # Reset cumulate_delta and set the new anchor time
            cumulate_netLongs = netLongs_val
            cumulate_netShorts = netShorts_val
            last_anchor_time = open_time - (open_time % period_seconds)  # Align to anchor period start
        elif cumulate_netLongs == 0 and cumulate_netShorts == 0:
            cumulate_netLongs = netLongs_val
            cumulate_netShorts = netShorts_val
        else:
            cumulate_netLongs += netLongs_val
            cumulate_netShorts += netShorts_val

        data[idx]["cumulativeNetLongs"] = cumulate_netLongs
        data[idx]["cumulativeNetShorts"] = cumulate_netShorts

    return data


def compute_net_position(entry, current):
    return {"cumulativeNetLongs": entry["netLongs"], "cumulativeNetShorts": entry["netShorts"]}


def compute_long_short_delta(entry, current):
    delta = entry["netLongs"] - entry["netShorts"]
    return {"cumulativeLongShortDelta": delta}


async def get_data(request: Request, params, background_tasks: BackgroundTasks):
    outer_keys = ["netLongs", "netShorts"]
    field_mapper = {"netLongs": ("$sum", 0), "netShorts": ("$sum", 1)}
    args = construct_args(params, field_mapper, Indicators.GLB_NLS.value)

    open_time = args["startTime"]
    period_seconds = ANCHOR_SECONDS[params.anchor]
    last_anchor_time = open_time - (open_time % period_seconds)
    args["startTime"] = last_anchor_time

    # Fetch from Redis
    redis_promise = [get_redis_data({**args, "exchange": exchange, "symbol": get_symbol(args["exchange"], params.coin)}) for exchange in params.exchange]
    redis_datas = await asyncio.gather(*redis_promise)

    # fetching the missing data from db
    db_data_promise = []
    for index, redis_data in enumerate(redis_datas):
        args["exchange"] = params.exchange[index]
        args["symbol"] = get_symbol(params.exchange[index], params.coin)
        db_start_date = find_first_missing_date(redis_data, args)
        db_data_promise.append(get_db_data({**args}, db_start_date))
    db_datas = await asyncio.gather(*db_data_promise)

    # updating redis with new db data
    for index, db_data in enumerate(db_datas):
        args["exchange"] = params.exchange[index]
        background_tasks.add_task(
            populate_redis,
            {**args, "exchange": params.exchange[index], "symbol": get_symbol(params.exchange[index], params.coin)},
            copy.deepcopy(db_data),
        )

    # Merge and aggregate data
    merged_data = [normalize_response(merge_db_redis_data(rd, db)) for rd, db in zip(redis_datas, db_datas)]
    agg_data = aggregate_non_nested_data(merged_data, outer_keys, args)

    if request.scope["path"] == "/v2/netLongShortDelta":
        for data in agg_data:
            data["netLongShortDelta"] = data["netLongs"] - data["netShorts"]

    if request.scope["path"] == "/v2/anchoredCLSD":
        # agg_data = accumulate_long_short_delta(agg_data, params.anchor)
        agg_data = accumulate_anchor(agg_data, anchor_period=params.anchor, compute_delta_fn=compute_long_short_delta, output_keys=["cumulativeLongShortDelta"], remove_keys=["netLongs", "netShorts"])
        del agg_data[: bisect.bisect_left(agg_data, open_time, key=lambda entry: entry["openDate"])]
    if request.scope["path"] == "/v2/anchoredCLS":
        agg_data = accumulate_anchor(agg_data, anchor_period=params.anchor, compute_delta_fn=compute_net_position, output_keys=["cumulativeNetLongs", "cumulativeNetShorts"])
        del agg_data[: bisect.bisect_left(agg_data, open_time, key=lambda entry: entry["openDate"])]

    background_tasks.add_task(logger, request, params, 200)
    return {"data": agg_data}
