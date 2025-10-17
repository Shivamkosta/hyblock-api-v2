import bisect
import copy

from fastapi import BackgroundTasks, HTTPException

from src.app.core.constants import ANCHOR_SECONDS, exchange_mapping
from src.app.core.enums import Indicators
from src.app.core.resource import Resources
from src.app.core.utilities.data_helper import (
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


def accumulate_top_trader_account_position(data, anchor_period):
    period_seconds = ANCHOR_SECONDS[anchor_period]
    hold_long_val = 0
    hold_short_val = 0
    last_anchor_time = None

    for idx, entry in enumerate(data):
        open_time = entry.get("openDate")
        if open_time is None:
            continue

        if "longAccountPct" not in entry or "shortAccountPct" not in entry:
            continue

        long_val = entry["longAccountPct"]
        short_val = entry["shortAccountPct"]

        if last_anchor_time is None or (open_time - last_anchor_time) >= period_seconds:
            hold_long_val = long_val
            hold_short_val = short_val
            last_anchor_time = open_time - (open_time % period_seconds)  # Align to anchor period start
            cumulate_long_pct = 0
            cumulate_short_pct = 0
        elif hold_long_val == 0 and hold_short_val == 0:
            hold_long_val = long_val
            hold_short_val = short_val
            cumulate_long_pct = 0
            cumulate_short_pct = 0
        else:
            cumulate_long_pct = long_val - hold_long_val
            cumulate_short_pct = short_val - hold_short_val

        data[idx]["longPct"] = cumulate_long_pct
        data[idx]["shortPct"] = cumulate_short_pct
        data[idx]["lsRatio"] = None
    return data


async def get_data(request, params, background_tasks: BackgroundTasks, resources: Resources):
    try:
        field_mapper = {
            "longAccountPct": ("$last", 0),
            "shortAccountPct": ("$last", 1),
            "longShortRatio": ("$last", 2),
        }
        args = (
            construct_args(params, field_mapper, Indicators.TOPLSP.value)
            if request.scope["path"] in {"/v2/topTraderPositions", "/v2/anchoredTopTraderPositions"}
            else construct_args(params, field_mapper, Indicators.TOPLSA.value)
        )
        args["symbol"] = get_symbol(args["exchange"], params.coin)
        args["path"] = request.scope["path"]
        args["collection_interval_in_second"] = 300
        open_time = args["startTime"]
        if request.scope["path"] in {"/v2/topTraderPositions", "/v2/topTraderAccounts"} and (
            params.advanceFilter.value != "none" and params.advanceFilter.value in {"anchor_1h", "anchor_4h", "anchor_1d"}
        ):
            period_seconds = ANCHOR_SECONDS[params.advanceFilter.value]
            last_anchor_time = open_time - (open_time % period_seconds)
            args["startTime"] = last_anchor_time

        # Attempt to retrieve data from Redis
        redis_data = await get_redis_data(args, resources.redis)

        # Identify the first missing timestamp in Redis data
        db_start_date = find_first_missing_date(redis_data, args)

        # Fetch missing data from the database
        db_data = await get_db_data(args, db_start_date, resources)

        if db_data:
            # Update Redis asynchronously in the background
            background_tasks.add_task(populate_redis, args, copy.deepcopy(db_data), resources.redis)
            # Merge Redis and DB data
            merged_data = normalize_response(merge_db_redis_data(redis_data, db_data))
        else:
            merged_data = normalize_response(redis_data)

        if request.scope["path"] in {"/v2/topTraderAccounts", "/v2/topTraderPositions"}:
            if params.advanceFilter.value != "none" and (params.advanceFilter.value in {"anchor_1h", "anchor_4h", "anchor_1d"}):
                merged_data = accumulate_top_trader_account_position(merged_data, params.advanceFilter.value)
                del merged_data[: bisect.bisect_left(merged_data, open_time, key=lambda entry: entry["openDate"])]
            else:
                for data in merged_data:
                    data["longPct"] = data["longAccountPct"]
                    data["shortPct"] = data["shortAccountPct"]
                    data["lsRatio"] = data["longShortRatio"]

        background_tasks.add_task(
            logger,
            request,
            {**params.dict(), "exchange": [exchange_mapping.get(e, e) for e in params.exchange]},
            200,
            "Request successful",
        )
        return sanitize_json_response(merged_data, args)

    except HTTPException:
        return raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )
