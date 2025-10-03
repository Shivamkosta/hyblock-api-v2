import asyncio
import bisect
import copy

from fastapi import BackgroundTasks, HTTPException, Request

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
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.logger import logger
from src.app.core.utilities.redis_helper import get_redis_data, populate_redis


def compute_oi_delta(entry, current):
    oi_delta = entry["close"] - entry["open"]
    return {"openInterestDelta": oi_delta}


async def get_data(request: Request, params, background_tasks: BackgroundTasks, resources: Resources):
    try:
        outer_keys = ["open", "high", "low", "close"]
        field_mapper = {"open": ("$first", 0), "high": ("$max", 1), "low": ("$min", 2), "close": ("$last", 3)}
        args = construct_args(params, field_mapper, Indicators.GLB_OI.value)
        open_time = args["startTime"]
        if request.scope["path"] == "/v2/anchoredOIDelta" or (
            request.scope["path"] == "/v2/openInterestDelta" and (params.advanceFilter is not None and params.advanceFilter.value in {"anchor-1h", "anchor-4h", "anchor-1d"})
        ):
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
        if not agg_data:
            return sanitize_json_response([], args, False)
        if request.scope["path"] == "/v2/openInterestDelta":
            if params.advanceFilter is not None and (params.advanceFilter.value in {"anchor-1h", "anchor-4h", "anchor-1d"}):
                agg_data = accumulate_anchor(agg_data, anchor_period=params.advanceFilter.value, compute_delta_fn=compute_oi_delta, output_keys=["openInterestDelta"], remove_keys=["close", "open"])
                del agg_data[: bisect.bisect_left(agg_data, open_time, key=lambda entry: entry["openDate"])]
            else:
                for data in agg_data:
                    data["openInterestDelta"] = data["close"] - data["open"]

        if request.scope["path"] == "/v2/anchoredOIDelta":
            agg_data = accumulate_anchor(agg_data, anchor_period=params.anchor, compute_delta_fn=compute_oi_delta, output_keys=["cumulativeOIDelta"], remove_keys=["close", "open"])
            del agg_data[: bisect.bisect_left(agg_data, open_time, key=lambda entry: entry["openDate"])]
        background_tasks.add_task(
            logger,
            request,
            {**params.dict(), "exchange": [exchange_mapping.get(e, e) for e in params.exchange]},
            200,
            "Request successful",
        )
        return sanitize_json_response(agg_data, args)

    except HTTPException:
        return raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )
