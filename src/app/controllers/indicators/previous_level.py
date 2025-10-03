import asyncio
import copy

from dateutil.relativedelta import relativedelta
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
from src.app.core.utilities.time_helper import get_utc_date


def add_a_month(open_date):
    open_date = get_utc_date(open_date)
    new_date = open_date + relativedelta(months=1)
    return int(new_date.timestamp()) - 60


async def get_data(request: Request, params, background_tasks: BackgroundTasks, aggregation_fields, resources: Resources):
    try:
        field_mapper = {"pdOpen": ("$last", 0), "pdHigh": ("$last", 1), "pdLow": ("$last", 2), "pdEq": ("$last", 4)}
        path_to_type = {"/v2/pdLevels": "day", "/v2/pmLevels": "month", "/v2/pwLevels": "week"}
        type = path_to_type.get(request.scope["path"])

        args = construct_args(
            params, field_mapper, Indicators.PDL.value if request.scope["path"] == "/v2/pdLevels" else Indicators.PWL.value if request.scope["path"] == "/v2/pwLevels" else Indicators.PML.value
        ) | {"aggregation_fields": aggregation_fields, "type": type}
        start_time = args["startTime"] - 86400
        args["collection_intervals"] = {"1m", "5m", "15m", "1h", "4h", "1d"}
        args["path"] = request.scope["path"]
        args["is_single_coll"] = True
        args["collection_interval_in_second"] = 86400
        if request.scope["path"] == "/v2/pdLevels":
            args["startTime"] = start_time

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
        if request.scope["path"] == "/v2/pdLevels":
            shifted_db_datas = [[{**item, "openDate": item["openDate"] + 86400} for item in inner_list] for inner_list in merged_data]
            merged_data = shifted_db_datas

        if request.scope["path"] in ("/v2/pwLevels", "/v2/pmLevels"):
            path = request.scope["path"]
            key_prefix = "pw" if path == "/v2/pwLevels" else "pm"
            for item in merged_data[0]:
                item[f"{key_prefix}Open"] = item.get("pdOpen")
                item[f"{key_prefix}High"] = item.get("pdHigh")
                item[f"{key_prefix}Low"] = item.get("pdLow")
                item[f"{key_prefix}Eq"] = item.get("pdEq")
                item["openDate"] = item.get("openDate")

                if path == "/v2/pwLevels":
                    item["closeDate"] = item.get("openDate", 0) + 604800
                else:
                    item["closeDate"] = add_a_month(item.get("openDate"))
        background_tasks.add_task(
            logger,
            request,
            {**params.dict(), "exchange": [exchange_mapping.get(e, e) for e in params.exchange]},
            200,
            "Request successful",
        )
        return sanitize_json_response(merged_data[0], args)

    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
