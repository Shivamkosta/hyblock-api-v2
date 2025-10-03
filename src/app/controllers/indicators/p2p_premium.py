import copy

from fastapi import BackgroundTasks, HTTPException, Request

from src.app.core.constants import exchange_mapping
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


async def get_data(request: Request, params, background_tasks: BackgroundTasks, resources: Resources):
    try:
        field_mapper = {"deviationFrom100Usdt": ("$last", 4), "deviationFrom100Usdc": ("$last", 5)}
        args = construct_args(params, field_mapper, Indicators.OKX_P2P.value)
        args["symbol"] = get_symbol(args["exchange"], params.coin)
        args["path"] = request.scope["path"]
        args["collection_interval_in_second"] = 300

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

        for data in merged_data:
            data["usdcPremium"] = data["deviationFrom100Usdc"]
            data["usdtPremium"] = data["deviationFrom100Usdt"]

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
