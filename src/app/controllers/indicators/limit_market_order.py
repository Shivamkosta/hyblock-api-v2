import asyncio
import copy

from fastapi import BackgroundTasks, HTTPException, Request

from src.app.core.constants import exchange_mapping
from src.app.core.enums import Indicators
from src.app.core.resource import Resources
from src.app.core.utilities.data_helper import (
    aggregate_exchange_nested_data,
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


async def get_data(request: Request, params, background_tasks: BackgroundTasks, aggregation_fields, resources: Resources):
    try:
        field_mapper = {
            "buySizeUSD": ("$sum", 0),
            "sellSizeUSD": ("$sum", 1),
            "buyMarketCount": ("$sum", 2),
            "sellMarketCount": ("$sum", 3),
            "buyLimitCount": ("$sum", 4),
            "sellLimitCount": ("$sum", 5),
            "buyLimitSizeUSD": ("$sum", 6),
            "sellLimitSizeUSD": ("$sum", 7),
        }
        outer_keys = params.bucket
        args = (
            construct_args(params, field_mapper, Indicators.GLB_MOC.value, outer_keys) | {"aggregation_fields": aggregation_fields}
            if request.scope["path"] in ["/v2/marketOrderCount", "/v2/marketOrderAverageSize"]
            else construct_args(params, field_mapper, Indicators.GLB_LOC.value, outer_keys) | {"aggregation_fields": aggregation_fields}
        )

        # Fetch from Redis
        redis_promise = [get_redis_data({**args, "exchange": exchange, "symbol": get_symbol(exchange, params.coin)}, resources.redis) for exchange in args["exchanges"]]
        redis_datas = await asyncio.gather(*redis_promise)

        # fetching the missing data from db
        db_data_promise = []
        for index, redis_data in enumerate(redis_datas):
            args["exchange"] = args["exchanges"][index]
            args["symbol"] = get_symbol(params.exchange[index], params.coin)
            db_start_date = find_first_missing_date(redis_data, args)
            db_data_promise.append(get_db_data({**args}, db_start_date, resources))
        db_datas = await asyncio.gather(*db_data_promise)

        # updating redis with new db data
        for db_data in db_datas:
            background_tasks.add_task(populate_redis, args, copy.deepcopy(db_data), resources.redis)

        # Merge and aggregate data
        merged_data = [normalize_response(merge_db_redis_data(rd, db)) for rd, db in zip(redis_datas, db_datas)]

        agg_data = aggregate_exchange_nested_data(merged_data, outer_keys, args)

        if request.scope["path"] == "/v2/marketOrderCount":
            for data in agg_data:
                data["buy"] = data["buyMarketCount"]
                data["sell"] = data["sellMarketCount"]
                data["total"] = data["buyMarketCount"] + data["sellMarketCount"]
                data["delta"] = data["buyMarketCount"] - data["sellMarketCount"]

        if request.scope["path"] == "/v2/marketOrderAverageSize":
            for data in agg_data:
                data["buy"] = data["sell"] = data["total"] = data["delta"] = 0
                if data["buyMarketCount"] != 0:
                    data["buy"] = data["buySizeUSD"] / data["buyMarketCount"]
                if data["sellMarketCount"] != 0:
                    data["sell"] = data["sellSizeUSD"] / data["sellMarketCount"]
                totalMarketCount = data["buyMarketCount"] + data["sellMarketCount"]
                if totalMarketCount != 0:
                    data["total"] = (data["buySizeUSD"] + data["sellSizeUSD"]) / totalMarketCount
                    data["delta"] = (data["buySizeUSD"] - data["sellSizeUSD"]) / totalMarketCount

        if request.scope["path"] == "/v2/limitOrderCount":
            for item in agg_data:
                item["buy"] = item["buyLimitCount"]
                item["sell"] = item["sellLimitCount"]
                item["total"] = item["buyLimitCount"] + item["sellLimitCount"]
                item["delta"] = item["buyLimitCount"] - item["sellLimitCount"]

        if request.scope["path"] == "/v2/limitOrderAverageSize":
            for item in agg_data:
                item["buy"] = item["sell"] = item["total"] = item["delta"] = 0
                if item["buyLimitCount"] != 0:
                    item["buy"] = item["sellSizeUSD"] / item["buyLimitCount"]
                if item["sellLimitCount"] != 0:
                    item["sell"] = item["buySizeUSD"] / item["sellLimitCount"]
                totalLimitCount = item["buyLimitCount"] + item["sellLimitCount"]
                if totalLimitCount != 0:
                    item["total"] = (item["buySizeUSD"] + item["sellSizeUSD"]) / totalLimitCount
                item["delta"] = item["buy"] - item["sell"]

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
