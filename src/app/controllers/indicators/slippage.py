import asyncio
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


def aggregate(exchanges_data, args, params):
    """
    Aggregates exchange data based on timestamps and specified fields.

    Args:
        exchanges_data (list): List of exchange datasets, each sorted by 'openDate'.
        outer_keys (list): Keys to aggregate (e.g., ['all', '0To100', ...]).
        args (dict): Must include 'startTime', 'endTime', and 'interval'.

    Returns:
        list: Aggregated data by timestamp, only for timestamps that had matching entries.
    """
    start_time, end_time, interval = args["startTime"], args["endTime"], args["interval"]
    result = []
    pointers = [0] * len(exchanges_data)

    while start_time <= end_time:
        result_data = {"openDate": start_time, "high": 0, "max": float("-inf"), "total": 0}
        matched = False

        for i, data in enumerate(exchanges_data):
            ptr = pointers[i]
            while ptr < len(data) and data[ptr]["openDate"] < start_time:
                ptr += 1

            if ptr < len(data) and data[ptr]["openDate"] == start_time:
                matched = True
                if params.tradeType.value == "all":
                    result_data["high"] += data[ptr].get("high", 0)
                    result_data["max"] = max(result_data["max"], data[ptr].get("high", 0))
                    result_data["total"] += data[ptr].get("total", 0)
                elif params.tradeType.value == "buy":
                    result_data["high"] += data[ptr].get("buyhigh", 0)
                    result_data["max"] = max(result_data["max"], data[ptr]["buyhigh"])
                    result_data["total"] += data[ptr]["buytotal"]
                elif params.tradeType.value == "sell":
                    result_data["high"] += data[ptr].get("sellhigh", 0)
                    result_data["max"] = max(result_data["max"], data[ptr]["sellhigh"])
                    result_data["total"] += data[ptr]["selltotal"]
                elif params.tradeType.value == "delta":
                    high_delta = data[ptr].get("buyhigh", 0) - data[ptr].get("sellhigh", 0)
                    result_data["high"] += high_delta
                    result_data["max"] = max(result_data["max"], high_delta)
                    result_data["total"] += data[ptr].get("buytotal", 0) - data[ptr].get("selltotal", 0)
                ptr += 1

            pointers[i] = ptr

        if matched:
            result.append(result_data)

        start_time += interval
    return result


async def get_data(request: Request, params, background_tasks: BackgroundTasks, resources: Resources):
    try:
        field_mapper = {"high": ("$max", 0), "total": ("$sum", 1), "sellhigh": ("$max", 2), "selltotal": ("$sum", 8), "buyhigh": ("$max", 4), "buytotal": ("$sum", 5)}
        args = construct_args(params, field_mapper, Indicators.GLB_SLP.value)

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
            background_tasks.add_task(
                populate_redis,
                {
                    **args,
                    "exchange": params.exchange[index],
                    "symbol": get_symbol(params.exchange[index], params.coin),
                },
                copy.deepcopy(db_data),
                resources.redis,
            )

        # Merge and aggregate data
        merged_data = [normalize_response(merge_db_redis_data(rd, db)) for rd, db in zip(redis_datas, db_datas)]
        agg_data = aggregate(merged_data, args, params)
        for item in agg_data:
            item["averageMax"] = item["high"] / len(params.exchange)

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
