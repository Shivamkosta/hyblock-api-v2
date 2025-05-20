import asyncio
import bisect
import copy

from fastapi import BackgroundTasks, HTTPException, Request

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
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.logger import logger
from src.app.core.utilities.redis_helper import get_redis_data, populate_redis


def accumulate_oi_delta(data, anchor_period="1h"):
    anchor_seconds = {"1h": 3600, "4h": 4 * 3600, "1d": 24 * 3600}
    period_seconds = anchor_seconds[anchor_period]
    cumulate_delta = 0
    last_anchor_time = None
    for idx, entry in enumerate(data):
        open_time = entry["openDate"]
        open_interest_delta = entry["close"] - entry["open"]
        # Determine if we need to reset based on the anchor period
        if last_anchor_time is None or (open_time - last_anchor_time) >= period_seconds:
            # Reset cumulate_delta and set the new anchor time
            cumulate_delta = open_interest_delta
            last_anchor_time = open_time - (open_time % period_seconds)  # Align to anchor period start
        elif cumulate_delta == 0:
            cumulate_delta = open_interest_delta
        else:
            # Accumulate the open_interest_delta
            cumulate_delta += open_interest_delta

        data[idx]["cumulativeOIDelta"] = cumulate_delta

    return data


def compute_oi_delta(entry, current):
    oi_delta = entry["close"] - entry["open"]
    return {"cumulativeOIDelta": oi_delta}


async def get_data(request: Request, params, background_tasks: BackgroundTasks):
    global open_time
    try:
        outer_keys = ["open", "high", "low", "close"]
        field_mapper = {"open": ("$first", 0), "high": ("$max", 1), "low": ("$min", 2), "close": ("$last", 3)}
        args = construct_args(params, field_mapper, Indicators.GLB_OI.value)
        if request.scope["path"] == "/v2/anchoredOIDelta":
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

        if request.scope["path"] == "/v2/openInterestDelta":
            for data in agg_data:
                data["openInterestDelta"] = data["close"] - data["open"]

        if request.scope["path"] == "/v2/anchoredOIDelta":
            # agg_data = accumulate_oi_delta(agg_data, params.anchor)
            agg_data = accumulate_anchor(agg_data, anchor_period=params.anchor, compute_delta_fn=compute_oi_delta, output_keys=["cumulativeOIDelta"], remove_keys=["close", "open"])
            del agg_data[: bisect.bisect_left(agg_data, open_time, key=lambda entry: entry["openDate"])]
        background_tasks.add_task(logger, request, params, 200)
        return {"data": agg_data}

    except HTTPException:
        return raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )
