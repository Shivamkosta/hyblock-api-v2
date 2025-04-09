import copy

from fastapi import BackgroundTasks, HTTPException

from src.app.core.enums import Indicators
from src.app.core.utilities.data_helper import (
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


async def get_data(request, params, background_tasks: BackgroundTasks):
    try:
        field_mapper = {
            "longAccountPct": ("$last", 0),
            "shortAccountPct": ("$last", 1),
            "longShortRatio": ("$last", 2),
        }
        args = construct_args(params, field_mapper, Indicators.TOPLSP.value) if request.scope["path"] == "/v2/topTraderPositions" else construct_args(params, field_mapper, Indicators.TOPLSA.value)

        args["symbol"] = get_symbol(args["exchange"], params.coin)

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

        sorted_data = sorted(merged_data, key=lambda x: x["openDate"])
        for data in sorted_data:
            data["longPct"] = data["longAccountPct"]
            data["shortPct"] = data["shortAccountPct"]
            data["lsRatio"] = data["longShortRatio"]

        background_tasks.add_task(logger, request, params, 200)
        return sorted_data

    except HTTPException:
        raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )
