import asyncio
import bisect
import copy
from collections import defaultdict
from datetime import datetime, timedelta

from fastapi import BackgroundTasks, HTTPException, Request

from src.app.core.constants import ANCHOR_SECONDS, INTERVALS, exchange_mapping
from src.app.core.enums import Indicators
from src.app.core.resource import Resources
from src.app.core.utilities.data_helper import (
    construct_args,
    find_first_missing_date,
    get_symbol,
    merge_db_redis_data,
    normalize_response,
    sanitize_json_response,
)
from src.app.core.utilities.db_helper import get_db_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.logger import logger
from src.app.core.utilities.redis_helper import get_redis_data, populate_redis


def accumulate_liquidation_levels(data, anchor_period="1h", keys=None):
    """
    Accumulate specified keys over defined anchor periods in the data.

    :param data: List of dictionaries containing 'openDate' and specified keys.
    :param anchor_period: The period to anchor accumulation ('1h', '4h', '1d').
    :param keys: List of keys to accumulate (e.g., ['totalCount', 'totalSize']).
    :return: Modified list with accumulated values for specified keys.
    """

    # anchor_seconds = {"1h": 3600, "4h": 4 * 3600, "1d": 24 * 3600}
    period_seconds = ANCHOR_SECONDS.get(anchor_period, 3600)  # Default to 1 hour if invalid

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
    key_map = {"/v2/liqLevelsCount": "totalCount", "/v2/liqLevelsSize": "totalSize"}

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


PATHS = {"/v2/liqLevelsCount", "/v2/liqLevelsSize"}
META_TYPES = ["high", "medium", "low"]
INDICATORS = [Indicators.LIQ_LLLA.value, Indicators.LIQ_LLSA.value]
COLLECTION_NAME = {Indicators.LIQ_LLLA.value: "long", Indicators.LIQ_LLSA.value: "short"}
temp_timeframe = {"1h", "4h", "1d"}


async def get_data(request: Request, params, background_tasks: BackgroundTasks, aggregation_fields, resources: Resources):
    try:
        field_mapper = {"totalSize": ("$last", 0), "totalCount": ("$last", 2)}
        params.startTime = params.startTime - INTERVALS[params.timeframe]
        args = construct_args(params, field_mapper, Indicators.LIQ_LLLA.value) | {"aggregation_fields": aggregation_fields}

        open_time = args["startTime"]
        # period_seconds = ANCHOR_SECONDS[params.anchor]
        # last_anchor_time = open_time - (open_time % period_seconds)
        # args["startTime"] = last_anchor_time
        if request.scope["path"] in {"/v2/liqLevelsCount", "/v2/liqLevelsSize"} and (params.advanceFilter.value != "none" and params.advanceFilter.value in {"anchor_1h", "anchor_4h", "anchor_1d"}):
            period_seconds = ANCHOR_SECONDS[params.advanceFilter.value]
            last_anchor_time = open_time - (open_time % period_seconds)
            args["startTime"] = last_anchor_time

        final_result = []

        if request.scope["path"] in PATHS:
            # Prepare Redis data fetch tasks
            redis_tasks = [
                get_redis_data(
                    {
                        **args,
                        "exchange": params.exchange,
                        "type": mt,
                        "indicator": ind,
                        "collection_name": (f"liquidation_levels_{COLLECTION_NAME[ind]}_1h" if params.timeframe in temp_timeframe else f"liquidation_levels_{COLLECTION_NAME[ind]}"),
                        "symbol": get_symbol(",".join(params.exchange), params.coin),
                    },
                    resources.redis,
                )
                for mt in META_TYPES
                for ind in INDICATORS
            ]
            redis_datas = await asyncio.gather(*redis_tasks)

            # Prepare DB fetch tasks
            db_tasks = []
            task_index = 0
            for mt in META_TYPES:
                for ind in INDICATORS:
                    redis_data = redis_datas[task_index]
                    args.update(
                        {
                            "exchange": ",".join(params.exchange),
                            "symbol": get_symbol(",".join(params.exchange), params.coin),
                            "type": mt,
                            "indicator": ind,
                            "collection_name": (f"liquidation_levels_{COLLECTION_NAME[ind]}_1h" if params.timeframe in temp_timeframe else f"liquidation_levels_{COLLECTION_NAME[ind]}"),
                        }
                    )
                    db_start_date = find_first_missing_date(redis_data, args)
                    db_tasks.append(get_db_data({**args}, db_start_date, resources))
                    task_index += 1

            db_datas = await asyncio.gather(*db_tasks)

            # Update Redis with new DB data
            for db_data in db_datas:
                background_tasks.add_task(populate_redis, args.copy(), copy.deepcopy(db_data), resources.redis)

            # Merge and normalize data
            merged_data = [normalize_response(merge_db_redis_data(redis_data, db_data)) for redis_data, db_data in zip(redis_datas, db_datas)]

            # Split long and short data
            long_data = [merged_data[i] for i in [0, 2, 4]]
            short_data = [merged_data[i] for i in [1, 3, 5]]

            long = get_total_size_and_count(long_data)
            short = get_total_size_and_count(short_data)

            long_diff = calculate_differences(long)
            short_diff = calculate_differences(short)
            delta = calculate_delta(long_diff, short_diff)
            final_result = format_liquidation_data(request.scope["path"], long_diff, short_diff, delta)

            # final_result = accumulate_liquidation_levels(formated_data, params.anchor, aggregation_fields)
            # final_result = final_result[bisect.bisect_left(final_result, open_time, key=lambda e: e["openDate"]):]
            if request.scope["path"] in {"/v2/liqLevelsCount", "/v2/liqLevelsSize"}:
                if params.advanceFilter.value != "none" and (params.advanceFilter.value in {"anchor_1h", "anchor_4h", "anchor_1d"}):
                    final_result = accumulate_liquidation_levels(final_result, params.advanceFilter.value, aggregation_fields)
                    final_result = final_result[bisect.bisect_left(final_result, open_time, key=lambda e: e["openDate"]) :]
                else:
                    final_result = format_liquidation_data(request.scope["path"], long_diff, short_diff, delta)

            if final_result:
                final_result.pop(0)

        background_tasks.add_task(
            logger,
            request,
            {**params.dict(), "exchange": [exchange_mapping.get(e, e) for e in params.exchange]},
            200,
            "Request successful",
        )
        return sanitize_json_response(final_result, args)

    except HTTPException:
        return raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Internal Server Error",
        )
