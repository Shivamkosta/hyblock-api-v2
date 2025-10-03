from collections import defaultdict

from fastapi import BackgroundTasks, HTTPException, Request

from src.app.core.constants import exchange_mapping
from src.app.core.enums import Indicators
from src.app.core.resource import Resources
from src.app.core.utilities.data_helper import (
    construct_args,
    get_symbol,
)
from src.app.core.utilities.db_helper import fetch_wbtc_db_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.logger import logger


async def get_data(request: Request, params, background_tasks: BackgroundTasks, resources: Resources):
    try:
        field_mapper = {"total": ("$sum", 0)}
        args = construct_args(params, field_mapper, Indicators.OKX_TTALU.value)
        args["collection_name"] = "orders"

        args["symbol"] = get_symbol(args["exchange"], params.coin)

        db_data = await fetch_wbtc_db_data(args, params, resources)
        result = []
        for item in db_data:
            if "" not in item:
                if item["type"] == "mint":
                    result.append({"openDate": int(item["timestamp"] / 1000), "mint": float(item["totalAmount"]), "burn": float(0), "member": item["merchantName"]})
                else:
                    result.append({"openDate": int(item["timestamp"] / 1000), "mint": float(0), "burn": float(item["totalAmount"]), "member": item["merchantName"]})
        aggregated_data = defaultdict(lambda: {"mint": 0, "burn": 0})

        for entry in result:
            open_date = entry["openDate"]
            aggregated_data[open_date]["mint"] += entry["mint"]
            aggregated_data[open_date]["burn"] += entry["burn"]

        final_result = [{"openDate": key, **values} for key, values in aggregated_data.items()]
        background_tasks.add_task(
            logger,
            request,
            {**params.dict(), "exchange": [exchange_mapping.get(e, e) for e in params.exchange]},
            200,
            "Request successful",
        )
        return {"data": final_result, "metadata": {"exchanges": [exchange_mapping[args["exchange"]]]}}

    except HTTPException:
        return raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )
