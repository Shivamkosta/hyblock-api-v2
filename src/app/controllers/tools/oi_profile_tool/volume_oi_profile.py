from datetime import datetime, timedelta, timezone

from fastapi import BackgroundTasks, HTTPException, Request

from src.app.controllers.tools.oi_profile_tool.utils.util import (
    addData,
    cached_cofficient,
    combine_trade_and_OI,
    fetch_list,
    fill_OI_gaps,
    final_output,
    get_db_query,
    get_intervals,
    get_tf_from_lookback,
    lookback_mapping,
)
from src.app.core.constants import INTERVAL, exchange_mapping
from src.app.core.resource import Resources
from src.app.core.utilities.data_helper import get_symbol
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.logger import logger


async def get_data(request: Request, params, background_tasks: BackgroundTasks, resources: Resources):
    try:
        background_tasks.add_task(logger, request, params, 200)
        profile_db, collection_name = "toolsGraphs", "OIProfile"
        args = {
            "exchange": ",".join(params.exchange).lower(),
            "coin": params.coin.lower(),
            "lookback": params.lookback.value,
            "profileType": params.profileType.value,
            "precision": params.precision.value,
        }
        args["symbol"] = get_symbol(args["exchange"], args["coin"])

        # Fetch precision data
        resp = await fetch_list(request.scope["path"], resources)
        precision_data = resp[1].get("precision")
        if args["symbol"] == "xbtusd":
            args["symbol"] = "btcusd"
        precise = precision_data[args["exchange"]][args["symbol"]][int(args["precision"])]

        # Compute date intervals
        new_lookback = lookback_mapping(args["lookback"])
        intervals = get_intervals(new_lookback)
        start_date, end_date = intervals["start_date"], intervals["end_date"]

        # Handle BitMEX symbol case
        if args["exchange"] == "bitmex" and args["symbol"] == "btcusd":
            args["symbol"] = "xbtusd"

        # Cache logic
        cached_key = f"{args['exchange']}_{new_lookback}_{args['symbol']}"
        cached_data = await cached_cofficient(profile_db, collection_name, cached_key, resources)
        if cached_data and datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z" <= cached_data["expirationDate"].strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z":
            tf_in_ms = INTERVAL[get_tf_from_lookback(new_lookback)]
            start_date = cached_data["lastUpdated"] + timedelta(milliseconds=tf_in_ms)
        else:
            cached_data = None

        # Fetch trade and OI data
        trade_data, oi_data = await get_db_query(args["exchange"], start_date, end_date, args["symbol"], new_lookback, resources)
        trade_map = {str(record["_id"].timestamp()): {"volume": record["volume"], "buyVolume": record["buyVolume"], "close": record["close"], "openDate": record["_id"]} for record in trade_data}

        # Combine trade and OI data
        open_interest_data = fill_OI_gaps(oi_data)
        combined_data_list = list(combine_trade_and_OI(trade_map, open_interest_data).values())

        # If no new data, return cached response
        if not combined_data_list and cached_data:
            return format_response(args, request.scope["path"], cached_data, precise, cached_data["currentPrice"], cached_data["lastUpdated"], cached_data["startDate"])

        # Update cache and prepare result object
        return_obj = (
            {"_id": cached_key, **addData(combined_data_list, cached_data), "currentPrice": trade_data[-1]["close"], "lastUpdated": combined_data_list[-1]["openDate"]}
            if cached_data
            else {"_id": cached_key, **addData(combined_data_list, None), "currentPrice": trade_data[-1]["close"], "lastUpdated": combined_data_list[-1]["openDate"]}
        )
        result = format_response(args, request.scope["path"], return_obj, precise, return_obj["currentPrice"], return_obj["lastUpdated"], cached_data["startDate"] if cached_data else start_date)
        exchange = exchange_mapping.get(args.get("exchange", []), args.get("exchange", []))

        return {"data": result, "metadata": {"exchanges": [exchange]}}
    except HTTPException:
        raise raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Internal Server Error")


def format_response(args, path, data, precise, current_price, last_updated, start_date):
    """Helper function to format the final response"""
    result_data = final_output(args, path, data, precise, current_price, last_updated, start_date)
    return [
        {"startDate": result_data["startDate"], "endDate": result_data["endDate"], "currentPrice": result_data["currentPrice"], "price": entry["price"], "size": entry["size"]}
        for entry in result_data["data"]
    ]
