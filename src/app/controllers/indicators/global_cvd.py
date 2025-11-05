import asyncio
from typing import Any

from fastapi import BackgroundTasks, Request

from src.app.core.constants import ANCHOR_SECONDS, exchange_mapping
from src.app.core.enums import Indicators
from src.app.core.resource import Resources
from src.app.core.utilities.data_helper import (
    accumulate_anchor,
    aggregate_exchange_nested_data,
    construct_args,
    find_first_missing_date,
    get_symbol,
    merge_db_redis_data,
    normalize_response,
    sanitize_json_response,
)
from src.app.core.utilities.db_helper import get_db_data
from src.app.core.utilities.logger import logger
from src.app.core.utilities.redis_helper import get_redis_data, populate_redis

FIELD_MAPPER = {"buyVolume": ("$sum", 0), "sellVolume": ("$sum", 1)}
INDICATOR = Indicators.GLB_CVD.value


def _compute_volume_delta(entry: dict[str, Any]):
    """Computes the volume delta from a data entry."""
    delta = entry.get("buyVolume", 0) - entry.get("sellVolume", 0)
    return {"volumeDelta": delta}


async def _fetch_data_from_redis(params, common_args, resources: Resources):
    """Fetches data from Redis for all specified exchanges."""
    redis_tasks = [
        get_redis_data(
            {
                **common_args,
                "exchange": exchange,
                "symbol": get_symbol(exchange, params.coin),
            },
            resources.redis,
        )
        for exchange in common_args["exchanges"]
    ]
    return await asyncio.gather(*redis_tasks)


async def _fetch_missing_data_from_db(params, redis_data_list, common_args, resources: Resources):
    """Identifies and fetches missing data from the database."""
    db_tasks = []
    for i, redis_data in enumerate(redis_data_list):
        exchange = common_args["exchanges"][i]
        symbol = get_symbol(exchange, params.coin)
        args_with_exchange = {**common_args, "exchange": exchange, "symbol": symbol}

        db_start_date = find_first_missing_date(redis_data, args_with_exchange)
        db_tasks.append(get_db_data(args_with_exchange, db_start_date, resources))

    return await asyncio.gather(*db_tasks)


def _handle_volume_delta_calculation(aggregated_data: list[dict[str, Any]]) -> None:
    """Calculates volume delta for each data point."""
    for data_point in aggregated_data:
        data_point["volumeDelta"] = data_point.pop("buyVolume", 0) - data_point.pop("sellVolume", 0)


def _handle_anchored_cvd_calculation(aggregated_data: list[dict[str, Any]], params: Any, open_time: int):
    """Calculates anchored CVD."""
    processed_data = accumulate_anchor(
        aggregated_data,
        anchor_period=params.advanceFilter,
        compute_delta_fn=lambda entry, _: _compute_volume_delta(entry),
        output_keys=["volumeDelta"],
        remove_keys=["buyVolume", "sellVolume"],
    )
    # Find the index of the first entry at or after the open_time
    start_index = next(
        (i for i, entry in enumerate(processed_data) if entry.get("openDate", 0) >= open_time),
        len(processed_data),
    )
    return processed_data[start_index:]


# --- Main Handler ---


async def get_data(request: Request, params: Any, background_tasks: BackgroundTasks, aggregation_fields: list[str], resources: Resources):
    """
    Orchestrates the fetching, processing, and aggregation of financial data.

    This function coordinates fetching data from Redis and the database,
    merging the results, and then performing calculations based on the
    request path (e.g., volume delta, anchored CVD).
    """
    outer_keys = params.bucket
    common_args = construct_args(params, FIELD_MAPPER, INDICATOR, outer_keys)
    common_args["aggregation_fields"] = aggregation_fields
    open_time = common_args.get("startTime", 0)
    request_path = request.scope["path"]
    if request_path == "/v2/volumeDelta" and (params.advanceFilter != "none" and params.advanceFilter in {"anchor_1h", "anchor_4h", "anchor_1d"}):
        period_seconds = ANCHOR_SECONDS.get(params.advanceFilter, 3600)  # Default to 1 hour
        last_anchor_time = open_time - (open_time % period_seconds)
        common_args["startTime"] = last_anchor_time

    # --- Data Fetching and Processing ---
    redis_data = await _fetch_data_from_redis(params, common_args, resources)
    db_data = await _fetch_missing_data_from_db(params, redis_data, common_args, resources)

    # --- Background Task to populate redis ---
    for data in db_data:
        if data:  # Only populate if there's new data
            background_tasks.add_task(populate_redis, common_args, data, resources.redis)

    # --- Data Merging and Aggregation ---
    merged_data = [normalize_response(merge_db_redis_data(r, d)) for r, d in zip(redis_data, db_data)]
    aggregated_data = aggregate_exchange_nested_data(merged_data, outer_keys, common_args)

    if request_path == "/v2/volumeRatio":
        for data_point in aggregated_data:
            buy = data_point.pop("buyVolume", 0.0)
            sell = data_point.pop("sellVolume", 0.0)
            total = buy + sell
            if total == 0:
                data_point["volumeRatio"] = 0
            else:
                data_point["volumeRatio"] = (buy - sell) / total

    if request_path == "/v2/volumeDelta":
        if params.advanceFilter != "none" and (params.advanceFilter in {"anchor_1h", "anchor_4h", "anchor_1d"}):
            aggregated_data = _handle_anchored_cvd_calculation(aggregated_data, params, open_time)
        else:
            for data_point in aggregated_data:
                data_point["volumeDelta"] = data_point.pop("buyVolume", 0) - data_point.pop("sellVolume", 0)

    background_tasks.add_task(
        logger,
        request,
        {**params.dict(), "exchange": [exchange_mapping.get(e, e) for e in params.exchange]},
        200,
        "Request successful",
    )
    return sanitize_json_response(aggregated_data, common_args)
