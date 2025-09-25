from fastapi import BackgroundTasks, HTTPException, Request

from src.app.core.enums import Indicators
from src.app.core.resource import Resources
from src.app.core.utilities.data_helper import (
    construct_args,
    get_symbol,
    sanitize_json_response,
)
from src.app.core.utilities.db_helper import fetch_trollbox_db_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.logger import logger


async def get_data(request: Request, params, background_tasks: BackgroundTasks, resources: Resources):
    try:
        field_mapper = {"total": ("$sum", 0)}
        args = construct_args(params, field_mapper, Indicators.OKX_TTALU.value)
        if request.scope["path"] == "/v2/trollbox":
            args["collection_name"] = "troll_box_raw"
        args["symbol"] = get_symbol(args["exchange"], params.coin)
        result = await fetch_trollbox_db_data(args, params, resources)
        for data in result:
            if data["totalSize"] < 0:
                data["openDate"] = int(data["timestamp"] / 1000)
                data["long"] = float(0)
                data["short"] = data["totalSize"]
                data["user"] = data["user"]
            else:
                data["openDate"] = int(data["timestamp"] / 1000)
                data["long"] = data["totalSize"]
                data["short"] = float(0)
                data["user"] = data["user"]
        background_tasks.add_task(logger, request, params, 200, "Request successfull")
        sorted_data = sorted(result, key=lambda x: x["openDate"])
        return sanitize_json_response(sorted_data, args)

    except HTTPException:
        return raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )
