import asyncio

from fastapi import BackgroundTasks, HTTPException, Request

from src.app.controllers.toptrader import get_data as top_trader_acc_data
from src.app.controllers.true_retail_long_short import get_data as true_retail_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.logger import logger


async def get_data(request: Request, params, background_tasks: BackgroundTasks):
    try:
        request_1 = Request({"type": "http", "method": "GET", "path": "/v2/topTraderAccounts", "headers": []})
        request_2 = Request({"type": "http", "method": "GET", "path": "/v2/trueRetailLongShort", "headers": []})

        response = await asyncio.gather(top_trader_acc_data(request_1, params, background_tasks), true_retail_data(request_2, params, background_tasks))
        tta = sorted(response[0], key=lambda x: x["openDate"])
        trls = sorted(response[1], key=lambda x: x["openDate"])

        result = []
        i, j = 0, 0

        while i < len(tta) and j < len(trls):
            if tta[i]["openDate"] < trls[j]["openDate"]:
                result.append({**tta[i], "trader_sentiment_gap": 0.0})
                i += 1
            elif tta[i]["openDate"] > trls[j]["openDate"]:
                result.append({**trls[j], "trader_sentiment_gap": 0.0})
                j += 1
            else:
                merged_entry = {**tta[i], **trls[j], "trader_sentiment_gap": tta[i]["longAccountPct"] - trls[j]["longAccountPct"]}
                result.append(merged_entry)
                i += 1
                j += 1

        while i < len(tta):
            result.append({**tta[i], "trader_sentiment_gap": 0.0})
            i += 1
        while j < len(trls):
            result.append({**trls[j], "trader_sentiment_gap": 0.0})
            j += 1

        background_tasks.add_task(logger, request, params, 200)
        return result

    except HTTPException:
        raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )
