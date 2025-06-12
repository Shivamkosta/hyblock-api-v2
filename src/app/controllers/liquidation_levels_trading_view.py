import asyncio
from collections import defaultdict
from datetime import datetime, timedelta

from fastapi import BackgroundTasks, HTTPException, Request

from src.app.core.database import get_collection_instance
from src.app.core.enums import Database, Indicators
from src.app.core.utilities.data_helper import (
    get_symbol,
)
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.time_helper import get_utc_date, get_utc_timestamp


def accumulate_liquidation_levels(data, anchor_period="1h", keys=None):
    """
    Accumulate specified keys over defined anchor periods in the data.

    :param data: List of dictionaries containing 'openDate' and specified keys.
    :param anchor_period: The period to anchor accumulation ('1h', '4h', '1d').
    :param keys: List of keys to accumulate (e.g., ['totalCount', 'totalSize']).
    :return: Modified list with accumulated values for specified keys.
    """

    anchor_seconds = {"1h": 3600, "4h": 4 * 3600, "1d": 24 * 3600}
    period_seconds = anchor_seconds.get(anchor_period, 3600)  # Default to 1 hour if invalid

    cumulative_values = {key: 0 for key in keys}
    last_anchor_time = None

    for idx, entry in enumerate(data):
        open_time = entry["openDate"]

        # Ensure open_time is a datetime object
        if isinstance(open_time, int):  # If it's a timestamp, convert it
            open_time = datetime.fromtimestamp(open_time)
        elif isinstance(open_time, str):  # If it's a string, parse it
            open_time = datetime.fromisoformat(open_time)

        # Align open_time to the anchor period start
        anchor_timestamp = open_time.timestamp() // period_seconds * period_seconds
        anchor_datetime = datetime.fromtimestamp(anchor_timestamp)  # Convert back to datetime

        # Determine if we need to reset based on the anchor period
        if last_anchor_time is None or (open_time - last_anchor_time) >= timedelta(seconds=period_seconds):
            cumulative_values = {key: entry.get(key, 0) for key in keys}
            last_anchor_time = anchor_datetime
        else:
            for key in keys:
                cumulative_values[key] += entry.get(key, 0)

        # Update the entry with cumulative values
        data[idx].update(cumulative_values)

    return data


def get_total_size_and_count(data):
    result = defaultdict(lambda: {"totalCount": 0, "totalSize": 0.0})

    for priority_group in data:  # high, medium, low
        for entry in priority_group:
            open_date = entry["openDate"]
            result[open_date]["totalCount"] += entry["totalCount"]
            result[open_date]["totalSize"] += entry["totalSize"]

    return [{"openDate": open_date, "totalCount": values["totalCount"], "totalSize": values["totalSize"]} for open_date, values in sorted(result.items())]


def calculate_differences(longs_data):
    prev_total_size, prev_total_count = 0, 0

    for data in longs_data:
        temp_prev_total_size = data["totalSize"]
        temp_prev_total_count = data["totalCount"]
        data["openDate"] = data["openDate"]
        data["totalSize"] = data["totalSize"] - prev_total_size
        data["totalCount"] = data["totalCount"] - prev_total_count
        prev_total_size = temp_prev_total_size
        prev_total_count = temp_prev_total_count

    return longs_data


def calculate_delta(long, short):
    return list(map(lambda l, s: {"openDate": l["openDate"], "totalSize": l["totalSize"] - s["totalSize"], "totalCount": l["totalCount"] - s["totalCount"]}, long, short))


def format_liquidation_data(path, long, short, delta):
    key_map = {"/v2/anchoredLiqLevelsCount": "totalCount", "/v2/anchoredLiqLevelsSize": "totalSize"}

    if path not in key_map:
        raise ValueError("Invalid path")

    key = key_map[path]

    # Create dictionaries for fast lookup by openDate
    long_dict = {item["openDate"]: item[key] for item in long}
    short_dict = {item["openDate"]: item[key] for item in short}
    delta_dict = {item["openDate"]: item[key] for item in delta}

    # Get all unique openDates
    all_dates = sorted(set(long_dict) | set(short_dict) | set(delta_dict))

    # Build merged output
    result = [
        {
            "openDate": date,
            f"longLiqLevel{'Count' if key == 'totalCount' else 'Size'}": long_dict.get(date, 0),
            f"shortLiqLevel{'Count' if key == 'totalCount' else 'Size'}": short_dict.get(date, 0),
            f"liqLevel{'Count' if key == 'totalCount' else 'Size'}Delta": delta_dict.get(date, 0),
        }
        for date in all_dates
    ]

    return result


PATHS = {"/v2/anchoredLiqLevelsCount", "/v2/anchoredLiqLevelsSize"}
META_TYPES = ["high", "medium", "low"]
INDICATORS = [Indicators.LIQ_LLLA.value, Indicators.LIQ_LLSA.value]
COLLECTION_NAME = {Indicators.LIQ_LLLA.value: "long", Indicators.LIQ_LLSA.value: "short"}
temp_timeframe = {"1h", "4h", "1d"}

threshold_mapping = {"1": 5, "2": 6, "3": 7}


async def get_data(request: Request, params, background_tasks: BackgroundTasks, aggregation_fields):
    try:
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

        results = []
        promises = []
        for pos in positions:
            collection_name = f"liquidation_levels_{pos}"
            db_collection = await get_collection_instance(Database.ANALYTICS_DATA.value, collection_name)
            for lev in leverage_values:
                query = {"ts": get_utc_date(args["timestamp"]), "metaData.exchange": ",".join(params.exchange), "metaData.symbol": args["symbol"], "metaData.type": lev}
                projection = {"ts": 1, "metaData": 1, "l": 1, "_id": 0}
                promises.append(db_collection.find_one(query, projection))

        response = await asyncio.gather(*promises)
        response_idx = 0
        for pos in positions:
            for lev in leverage_values:
                levels = response[response_idx]["l"]
                for level in levels:
                    if level is not None:
                        ratio = level[1] / level[2] if level[2] != 0 else 0
                        in_ratio = args["oidv"][0] < ratio < args["oidv"][1]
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
                                    "openDuration": level[4],
                                }
                            )
                response_idx += 1
        # background_tasks.add_task(logger, request, params, 200)

        return {"data": results, "metadata": {"exchanges": ["binance"]}}

    except HTTPException:
        return raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Internal Server Error",
        )
