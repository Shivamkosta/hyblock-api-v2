import asyncio

from dateutil.relativedelta import relativedelta
from fastapi import BackgroundTasks, HTTPException, Request

from src.app.controllers.indicators.klines import trade_data as get_trade_data
from src.app.controllers.tools.liq_level_tool.utils.util import (
    calculate,
    calculate_threshold,
    close_multiply_coefficient,
    get_coefficient,
    get_threshold_list,
    get_utc_date,
    get_utc_timestamp,
    mark_liquidation_candles,
    transform_trade_data,
)
from src.app.core.constants import INTERVALS, LEVERAGE_MAP, exchange_mapping
from src.app.core.resource import Resources
from src.app.core.utilities.data_helper import get_symbol
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.logger import logger
from src.app.core.utilities.time_helper import get_time_list


def get_cumulative_delta(trade_data):
    return [
        {
            "timestamp": trade_data["x"][-1],
            "totalLongLiquidationSize": trade_data.get("lvSize", 0),
            "totalLongLiquidationCount": trade_data.get("lvCount", 0),
            "totalShortLiquidationSize": trade_data.get("svSize", 0),
            "totalShortLiquidationCount": trade_data.get("svCount", 0),
            "totalSizeLiquidationDelta": trade_data.get("lvSize", 0) - trade_data.get("svSize", 0),
            "totalCountLiquidationDelta": trade_data.get("lvCount", 0) - trade_data.get("svCount", 0),
        }
    ]


async def fetch_data(args, background_tasks, request, resources: Resources):
    backend_config = await get_coefficient()
    args["exchanges"] = args["exchange"]
    args["exchange"] = args["exchange"]
    args["timeframe"] = "1m"
    args["endTime"] = args["end_time"]
    args["startTime"] = args["endTime"] - relativedelta(days=5)
    args["endTime"] = get_utc_timestamp(args["endTime"])
    args["startTime"] = get_utc_timestamp(args["startTime"])
    args["is_short_requested"] = "short" in args["position"]
    args["is_long_requested"] = "long" in args["position"]
    args["interval"] = (INTERVALS[args["timeframe"]],)
    args["symbol"] = get_symbol(args["exchange"], args.get("coin") if isinstance(args, dict) else getattr(args, "coin", None))
    args["outer_keys"] = args.get("outer_keys") or ["d"]
    args["timelist"] = get_time_list({"startTime": int(args["startTime"]), "endTime": int(args["endTime"]), "interval": INTERVALS[args["timeframe"]]})

    response = await asyncio.gather(get_trade_data(args, background_tasks, resources, req_from="level_tool"), get_threshold_list(args, resources))

    threshold_list = response[1]
    trade_data = transform_trade_data(response[0])
    # this runs when there is no threshold in db
    if not threshold_list:
        await calculate_threshold(trade_data, threshold_list, args, resources)

    mark_liquidation_candles(threshold_list, trade_data)
    close_multiply_coefficient(trade_data, backend_config["backend_config"][args["coin"]][args["exchange"]], args)
    result = []
    calculate(trade_data, args, result, request.scope["path"])
    if request.scope["path"] == "/v2/cumulativeLiqLevel":
        result = get_cumulative_delta(trade_data)
    return result


async def get_data(request: Request, params, background_tasks: BackgroundTasks, resources: Resources):
    try:
        params = params.model_dump()
        field_mapper = {"open": ("$first", 0), "high": ("$max", 1), "low": ("$min", 2), "close": ("$last", 3), "buyVolume": ("$sum", 5), "sellVolume": ("$sum", 6)}
        exchange = ",".join(params["exchange"]).lower()
        coin = params["coin"].lower()
        leverage = params["leverage"]
        leverage = [LEVERAGE_MAP.get(lv, lv) for lv in leverage] if isinstance(leverage, list) else [LEVERAGE_MAP.get(leverage, leverage)]
        timestamp = params["timestamp"]
        position = params["position"]

        if timestamp:
            timestamp = int(timestamp)
            params["end_time"] = get_utc_date(timestamp).replace(second=0, microsecond=0)
        else:
            params["end_time"] = get_utc_date().replace(second=0, microsecond=0)

        args = {
            "exchange": exchange,
            "coin": coin,
            "leverage": leverage,
            "timestamp": timestamp,
            "field_mapper": field_mapper,
            "collection_name": "trade",
            "indicator": "TRADE",
            "end_time": params["end_time"],
            "position": position,
        }
        background_tasks.add_task(logger, request, params, 200)
        result = await fetch_data(args, background_tasks, request, resources)
        exchange = args.get("exchange", "")
        exchange_list = [e.strip() for e in exchange.split(",") if e.strip()]
        transformed_exchanges = [exchange_mapping.get(ex, ex) for ex in exchange_list]
        background_tasks.add_task(
            logger,
            request,
            {
                **params,  # keep everything else the same
                "exchange": [exchange_mapping.get(e, e) for e in params.get("exchange", [])],
            },
            200,
            "Request successful",
        )
        # background_tasks.add_task(logger, request, params, 200, "Request successful")
        return {"data": result, "metadata": {"exchanges": transformed_exchanges}}

    except HTTPException as e:
        raise raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message=f"{e}")
