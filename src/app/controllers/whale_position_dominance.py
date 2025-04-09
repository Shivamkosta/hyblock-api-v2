import asyncio

from fastapi import BackgroundTasks, HTTPException, Request

from src.app.controllers.toptrader import get_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.logger import logger


async def get_result(request: Request, params, background_tasks: BackgroundTasks):
    try:
        request_1 = Request({"type": "http", "method": "GET", "path": "/v2/topTraderPositions", "headers": []})
        request_2 = Request({"type": "http", "method": "GET", "path": "/v2/topTraderAccounts", "headers": []})

        response = await asyncio.gather(get_data(request_1, params, background_tasks), get_data(request_2, params, background_tasks))
        ttp = sorted(response[0], key=lambda x: x["openDate"])
        tta = sorted(response[1], key=lambda x: x["openDate"])

        i, j = 0, 0
        result = []

        while i < len(ttp) and j < len(tta):
            if ttp[i]["openDate"] < tta[j]["openDate"]:
                result.append({**ttp[i], "whale_position_dominance": 0.0})
                i += 1
            elif ttp[i]["openDate"] > tta[j]["openDate"]:
                result.append({**tta[j], "whale_position_dominance": 0.0})
                j += 1
            else:
                merged_entry = {**ttp[i], **tta[j], "whale_position_dominance": ttp[i]["longAccountPct"] - tta[j]["longAccountPct"]}
                result.append(merged_entry)
                i += 1
                j += 1

        while i < len(ttp):
            result.append({**ttp[i], "whale_position_dominance": 0.0})
            i += 1

        while j < len(tta):
            result.append({**tta[j], "whale_position_dominance": 0.0})
            j += 1

        background_tasks.add_task(logger, request, params, 200)
        return result
    except HTTPException:
        raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )
