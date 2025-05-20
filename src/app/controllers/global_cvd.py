import asyncio
import bisect
import copy

from fastapi import BackgroundTasks, Request

from src.app.core.constants import ANCHOR_SECONDS
from src.app.core.enums import Indicators
from src.app.core.utilities.data_helper import (
    accumulate_anchor,
    aggregate_exchange_nested_data,
    construct_args,
    find_first_missing_date,
    get_symbol,
    merge_db_redis_data,
    normalize_response,
)
from src.app.core.utilities.db_helper import get_db_data
from src.app.core.utilities.logger import logger
from src.app.core.utilities.redis_helper import get_redis_data, populate_redis


def accumulate_volume_delta(data, anchor_period="1d"):
    period_seconds = ANCHOR_SECONDS[anchor_period]
    cumulate_delta = 0
    last_anchor_time = None
    for idx, entry in enumerate(data):
        open_time = entry["openDate"]
        volume_delta = entry["buyVolume"] - entry["sellVolume"]
        # Determine if we need to reset based on the anchor period
        if last_anchor_time is None or (open_time - last_anchor_time) >= period_seconds:
            # Reset cumulate_delta and set the new anchor time
            cumulate_delta = volume_delta
            last_anchor_time = open_time - (open_time % period_seconds)  # Align to anchor period start
        elif cumulate_delta == 0:
            cumulate_delta = volume_delta
        else:
            # Accumulate the volume delta
            cumulate_delta += volume_delta

        data[idx]["cumulativeDelta"] = cumulate_delta
        del data[idx]["buyVolume"]
        del data[idx]["sellVolume"]
    return data


def compute_volume_delta(entry, _):
    delta = entry["buyVolume"] - entry["sellVolume"]
    return {"cumulativeDelta": delta}


async def get_data(request: Request, params, background_tasks: BackgroundTasks, aggregation_fields):
    global open_time
    field_mapper = {"buyVolume": ("$sum", 0), "sellVolume": ("$sum", 1)}
    outer_keys = params.bucket
    args = construct_args(params, field_mapper, Indicators.GLB_CVD.value, outer_keys) | {"aggregation_fields": aggregation_fields}
    if request.scope["path"] == "/v2/anchoredCVD":
        open_time = args["startTime"]
        period_seconds = ANCHOR_SECONDS[params.anchor]
        last_anchor_time = open_time - (open_time % period_seconds)
        args["startTime"] = last_anchor_time

    # Fetch from Redis
    redis_promise = [get_redis_data({**args, "exchange": exchange, "symbol": get_symbol(exchange, params.coin)}) for exchange in args["exchanges"]]
    redis_datas = await asyncio.gather(*redis_promise)

    # fetching the missing data from db
    db_data_promise = []
    for index, redis_data in enumerate(redis_datas):
        args["exchange"] = args["exchanges"][index]
        args["symbol"] = get_symbol(params.exchange[index], params.coin)
        db_start_date = find_first_missing_date(redis_data, args)
        db_data_promise.append(get_db_data({**args}, db_start_date))
    db_datas = await asyncio.gather(*db_data_promise)

    # updating redis with new db data
    for db_data in db_datas:
        background_tasks.add_task(populate_redis, args, copy.deepcopy(db_data))

    # Merge and aggregate data
    merged_data = [normalize_response(merge_db_redis_data(rd, db)) for rd, db in zip(redis_datas, db_datas)]
    agg_data = aggregate_exchange_nested_data(merged_data, outer_keys, args)
    if request.scope["path"] == "/v2/volumeDelta":
        for idx, data in enumerate(agg_data):
            agg_data[idx]["volumeDelta"] = data["buyVolume"] - data["sellVolume"]
            del agg_data[idx]["buyVolume"], agg_data[idx]["sellVolume"]

    if request.scope["path"] == "/v2/anchoredCVD":
        # agg_data = accumulate_volume_delta(agg_data, params.anchor)
        # agg_data = accumulate_anchor(agg_data, params.anchor, compute_delta=lambda e: e['buyVolume'] - e['sellVolume'], result_key= "cumulativeDelta", reset_condition=lambda x: x == 0)
        agg_data = accumulate_anchor(agg_data, anchor_period=params.anchor, compute_delta_fn=compute_volume_delta, output_keys=["cumulativeDelta"], remove_keys=["buyVolume", "sellVolume"])
        del agg_data[: bisect.bisect_left(agg_data, open_time, key=lambda entry: entry["openDate"])]
    background_tasks.add_task(logger, request, params, 200)
    return {"data": agg_data}
