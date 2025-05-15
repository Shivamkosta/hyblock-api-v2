import bisect
import copy

from fastapi import BackgroundTasks, HTTPException, Request

from src.app.core.constants import ANCHOR_SECONDS
from src.app.core.enums import Indicators
from src.app.core.utilities.data_helper import (
    accumulate_anchor,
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


def accumulate_whale_retail_delta(data, anchor_period):
    anchor_seconds = {"1h": 3600, "4h": 4 * 3600, "1d": 24 * 3600}
    period_seconds = anchor_seconds[anchor_period]
    hold_delta_val = 0
    last_anchor_time = None

    for idx, entry in enumerate(data):
        if not isinstance(entry, dict) or "openDate" not in entry or "rwValue" not in entry:
            continue

        open_time = entry["openDate"]
        delta_val = entry["rwValue"]

        if last_anchor_time is None or (open_time - last_anchor_time) >= period_seconds:
            hold_delta_val = delta_val
            last_anchor_time = open_time - (open_time % period_seconds)
            cumulate_rwDelta = 0
        elif hold_delta_val == 0:
            hold_delta_val = delta_val
            cumulate_rwDelta = 0
        else:
            cumulate_rwDelta = hold_delta_val - delta_val

        data[idx]["cumulativeWhaleRetailDelta"] = cumulate_rwDelta

    return data


def compute_rw_delta(entry, hold):
    delta_val = entry.get("rwValue", 0)
    if hold is None:
        return {"cumulativeWhaleRetailDelta": 0, "_hold": delta_val}

    hold_val = hold.get("_hold", 0)
    delta = hold_val - delta_val if hold_val != 0 else 0
    return {"cumulativeWhaleRetailDelta": delta, "_hold": hold_val}


async def get_data(request: Request, params, background_tasks: BackgroundTasks):
    try:
        field_mapper = {"rwValue": ("$last", 0)}
        args = construct_args(params, field_mapper, Indicators.BINANCE_RW.value)
        args["symbol"] = get_symbol(args["exchange"], params.coin)
        args["collection_intervals"] = {"5m"}
        args["path"] = request.scope["path"]

        open_time = args["startTime"]
        period_seconds = ANCHOR_SECONDS[params.anchor]
        last_anchor_time = open_time - (open_time % period_seconds)
        args["startTime"] = last_anchor_time

        # Attempt to retrieve data from Redis
        redis_data = await get_redis_data(args)

        # Identify the first missing timestamp in Redis data
        db_start_date = find_first_missing_date(redis_data, args)

        # Fetch missing data from the database
        db_data = await get_db_data(args, db_start_date)
        if db_data:
            # Update Redis asynchronously in the background
            background_tasks.add_task(populate_redis, args, copy.deepcopy(db_data))
            # Merge Redis and DB data
            merged_data = normalize_response(merge_db_redis_data(redis_data, db_data))
        else:
            merged_data = normalize_response(redis_data)

        # sorted_data = sorted(merged_data, key=lambda x: x["openDate"])

        if request.scope["path"] == "/v2/whaleRetailDelta":
            for data in merged_data:
                data["whaleRetailDelta"] = data["rwValue"]

        if request.scope["path"] == "/v2/anchoredWhaleRetailDelta":
            # merged_data = accumulate_whale_retail_delta(merged_data, params.anchor)
            merged_data = accumulate_anchor(merged_data, anchor_period=params.anchor, compute_delta_fn=compute_rw_delta, output_keys=["cumulativeWhaleRetailDelta", "_hold"], remove_keys=["_hold"])
            del merged_data[: bisect.bisect_left(merged_data, open_time, key=lambda entry: entry["openDate"])]

        background_tasks.add_task(logger, request, params, 200)
        return {"data": merged_data}

    except HTTPException:
        return raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )
