import asyncio
import copy

from fastapi import BackgroundTasks, HTTPException, Request

from src.app.core.constants import exchange_mapping
from src.app.core.enums import Indicators
from src.app.core.resource import Resources
from src.app.core.utilities.data_helper import (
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


async def get_data(request: Request, params, background_tasks: BackgroundTasks, resources: Resources):
    try:
        outer_keys = ["transferOfContracts", "participationRatio", "volume", "oiDelta"]
        field_mapper = {"transferOfContracts": ("$sum", 0), "participationRatio": ("$sum", 1), "oiDelta": ("$sum", 2), "volume": ("$sum", 3)}
        args = construct_args(params, field_mapper, Indicators.GLB_TCPR.value)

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

        if request.scope["path"] == "/v2/participationRatio":
            for idx, item in enumerate(agg_data):
                volume = item.get("volume") or 0
                oi_delta = item.get("oiDelta") or 0
                if volume != 0:
                    ratio = oi_delta / volume
                    agg_data[idx]["participationRatio"] = ratio if -1 <= ratio <= 1 else 0
                else:
                    agg_data[idx]["participationRatio"] = 0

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
