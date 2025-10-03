from fastapi import BackgroundTasks, HTTPException, Request

from src.app.core.constants import exchange_mapping
from src.app.core.enums import Indicators
from src.app.core.resource import Resources
from src.app.core.utilities.data_helper import (
    construct_args,
    get_symbol,
    sanitize_json_response,
)
from src.app.core.utilities.db_helper import fetch_leaderboard_db_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.logger import logger


async def get_data(request: Request, params, background_tasks: BackgroundTasks, resources: Resources):
    try:
        field_mapper = {"total": ("$sum", 0)}
        args = construct_args(params, field_mapper, Indicators.OKX_TTALU.value)
        args["collection_name"] = "leaderboard"
        if request.scope["path"] == "/v2/leaderboardNotionalProfit":
            args["type"] = "notional"
        else:
            args["type"] = "roe"
        args["symbol"] = get_symbol(args["exchange"], params.coin)
        result = await fetch_leaderboard_db_data(args, params, resources)
        for idx, item in enumerate(result):
            if params.user == "all":
                result[idx]["total"] = item["value"]
                result[idx]["openDate"] = int(item["ts"].timestamp())
            else:
                result[idx]["total"] = item["b"][0][0]
                result[idx]["openDate"] = int(item["ts"].timestamp())
        background_tasks.add_task(
            logger,
            request,
            {**params.dict(), "exchange": [exchange_mapping.get(e, e) for e in params.exchange]},
            200,
            "Request successful",
        )
        return sanitize_json_response(result, args)

    except HTTPException:
        return raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )
