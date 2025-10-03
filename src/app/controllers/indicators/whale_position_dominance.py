import asyncio

from fastapi import BackgroundTasks, HTTPException, Request

from src.app.controllers.indicators.toptrader import get_data
from src.app.core.constants import exchange_mapping
from src.app.core.resource import Resources
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.logger import logger


async def get_result(params, request: Request, background_tasks: BackgroundTasks, resources: Resources):
    try:
        request_1 = Request({"type": "http", "method": "GET", "path": "/v2/topTraderPositions", "headers": []})
        request_2 = Request({"type": "http", "method": "GET", "path": "/v2/topTraderAccounts", "headers": []})

        response = await asyncio.gather(get_data(request_1, params, background_tasks, resources), get_data(request_2, params, background_tasks, resources))
        ttp = response[0]["data"]
        tta = response[1]["data"]

        i, j = 0, 0
        result = []

        while i < len(ttp) and j < len(tta):
            if ttp[i]["openDate"] < tta[j]["openDate"]:
                result.append({**ttp[i], "whalePositionDominance": 0.0})
                i += 1
            elif ttp[i]["openDate"] > tta[j]["openDate"]:
                result.append({**tta[j], "whalePositionDominance": 0.0})
                j += 1
            else:
                merged_entry = {**ttp[i], **tta[j], "whalePositionDominance": ttp[i]["longPct"] - tta[j]["longPct"]}
                result.append(merged_entry)
                i += 1
                j += 1

        if isinstance(result, list) and params.sort.value != "asc":
            result.reverse()
        exchanges = params.exchange
        updated_exchanges = [exchange_mapping.get(exch, exch) for exch in exchanges]
        background_tasks.add_task(
            logger,
            request,
            {**params.dict(), "exchange": [exchange_mapping.get(e, e) for e in params.exchange]},
            200,
            "Request successful",
        )
        return {"data": result, "metadata": {"exchanges": updated_exchanges}}
    except HTTPException:
        return raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )
