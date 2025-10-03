import asyncio
from datetime import timedelta

from fastapi import BackgroundTasks, HTTPException, Request

from src.app.core.constants import exchange_mapping
from src.app.core.enums import Database
from src.app.core.resource import Resources
from src.app.core.utilities.data_helper import (
    get_symbol,
)
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.logger import logger
from src.app.core.utilities.time_helper import get_utc_date, get_utc_timestamp

threshold_mapping = {"1": 5, "2": 6, "3": 7}


async def get_data(request: Request, params, background_tasks: BackgroundTasks, resources: Resources):
    try:
        results = []
        promises = []
        args = {
            "exchange": params.exchange,
            "openDurationInDays": params.openDuration * 1440,  # 1 To 99 in days
            "tier": params.tier.value,  # 1,2,3
            "leverage": params.leverage.value.lower(),  # high,low,medium,all
            "position": params.position.value.lower(),  # long,short,all
            "oidv": params.oidv,  # [-1,1]
            "timestamp": params.timestamp,
            "symbol": get_symbol(",".join(params.exchange), params.coin),
        }
        leverage_values = {"high", "medium", "low"} if args["leverage"] == "all" else {args["leverage"]}
        positions = {"long", "short"} if args["position"] == "all" else {args["position"]}
        for pos in positions:
            collection_name = f"liquidation_levels_{pos}"
            db_collection = resources.mongo[Database.ANALYTICS_DATA.value][collection_name]
            for lev in leverage_values:
                query = {"ts": get_utc_date(args["timestamp"]), "metaData.exchange": ",".join(params.exchange), "metaData.symbol": args["symbol"], "metaData.type": lev}
                projection = {"ts": 1, "metaData": 1, "l": 1, "_id": 0}
                promises.append(db_collection.find_one(query, projection))

        response = await asyncio.gather(*promises)
        response_idx = 0
        for pos in positions:
            for lev in leverage_values:
                if response[response_idx] is None:
                    continue
                levels = response[response_idx]["l"]
                for level in levels:
                    if (
                        level is not None
                    ):  # level[0]: price, level[1]: oiDelta, level[2]: volume, level[3]: size, level[4]: duration, level[5]: threshold, level[6]: threshold_two, level['7]: threshold_three
                        ratio = level[1] / level[2] if level[2] != 0 else 0
                        in_ratio = args["oidv"][0] <= ratio <= args["oidv"][1]
                        in_threshold = level[3] > level[threshold_mapping[args["tier"]]]
                        if level[4] < args["openDurationInDays"] and in_ratio and in_threshold:
                            results.append(
                                {
                                    "timestamp": args["timestamp"],
                                    "creationDate": int(get_utc_timestamp(get_utc_date(args["timestamp"]) - timedelta(minutes=level[4]))),
                                    "tier": args["tier"],
                                    "price": level[0],
                                    "leverage": lev,
                                    "side": pos,
                                    "openDuration": level[4] // 1440,
                                }
                            )
                response_idx += 1
        transformed_exchange = [exchange_mapping.get(ex, ex) for ex in params.exchange]
        background_tasks.add_task(
            logger,
            request,
            {**params.dict(), "exchange": transformed_exchange},
            200,
            "Request successful",
        )
        return {"data": results, "metadata": {"exchanges": transformed_exchange}}

    except HTTPException:
        return raise_http_exception(
            status_code=500,
            error_code="INTERNAL_SERVER_ERROR",
            message="Internal Server Error",
        )
