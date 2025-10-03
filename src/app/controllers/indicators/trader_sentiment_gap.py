import asyncio

from fastapi import BackgroundTasks, HTTPException, Request

from src.app.controllers.indicators.toptrader import get_data as top_trader_acc_data
from src.app.controllers.indicators.true_retail_long_short import get_data as true_retail_data
from src.app.core.constants import exchange_mapping
from src.app.core.resource import Resources
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.logger import logger


async def get_data(request: Request, params, background_tasks: BackgroundTasks, resources: Resources):
    try:
        request_1 = Request({"type": "http", "method": "GET", "path": "/v2/topTraderAccounts", "headers": []})
        request_2 = Request({"type": "http", "method": "GET", "path": "/v2/trueRetailLongShort", "headers": []})

        response = await asyncio.gather(top_trader_acc_data(request_1, params, background_tasks, resources), true_retail_data(request_2, params, background_tasks, resources))
        tta = response[0]["data"]
        trls = response[1]["data"]
        result = []
        i, j = 0, 0

        while i < len(tta) and j < len(trls):
            if tta[i]["openDate"] < trls[j]["openDate"]:
                result.append({**tta[i], "traderSentimentGap": 0.0})
                i += 1
            elif tta[i]["openDate"] > trls[j]["openDate"]:
                result.append({**trls[j], "traderSentimentGap": 0.0})
                j += 1
            else:
                merged_entry = {**tta[i], **trls[j], "traderSentimentGap": tta[i]["longPct"] - trls[j]["longPct"]}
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
            {**params.model_dump(), "exchange": [exchange_mapping.get(e, e) for e in params.exchange]},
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
