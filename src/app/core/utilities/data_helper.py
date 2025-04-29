from datetime import timezone
from enum import Enum

from src.app.core.constants import COLLECTION, INTERVALS, REVERSE_BUCKET, REVERSE_DEPTH
from src.app.core.utilities.time_helper import get_time_list, round_down_timestamp


def find_first_missing_date(redisdata, args):
    redis_index = 0
    temp_start_time = args["startTime"]
    interval = args["interval"]
    while temp_start_time <= args["endTime"]:
        if redis_index >= len(redisdata) or temp_start_time != redisdata[redis_index]["_id"].timestamp():
            return temp_start_time
        if temp_start_time == redisdata[redis_index]["_id"].timestamp():
            redis_index += 1
        temp_start_time += interval
    return None


def merge_db_redis_data(redis_data, db_data):
    db_index = 0
    redis_index = 0
    resultant = []
    while redis_index < len(redis_data) or db_index < len(db_data):
        # If db_data is exhausted, take from redis_data
        if db_index >= len(db_data):
            resultant.append(redis_data[redis_index])
            redis_index += 1
        # If redis_data is exhausted, take from db_data
        elif redis_index >= len(redis_data):
            resultant.append(db_data[db_index])
            db_index += 1
        # Compare timestamps and merge correctly
        elif redis_data[redis_index]["_id"].timestamp() == db_data[db_index]["_id"].timestamp():
            resultant.append(db_data[db_index])  # Prefer DB data over Redis
            redis_index += 1
            db_index += 1
        elif redis_data[redis_index]["_id"].timestamp() < db_data[db_index]["_id"].timestamp():
            resultant.append(redis_data[redis_index])
            redis_index += 1
        else:
            resultant.append(db_data[db_index])
            db_index += 1
    return resultant


def normalize_response(response):
    for data in response:
        if data["_id"].tzinfo is None:
            data["_id"] = data["_id"].replace(tzinfo=timezone.utc)
        data["openDate"] = int(data["_id"].timestamp())
        del data["_id"]
    return response


class DotDict(dict):
    """Allows both dot and dict-style access"""

    def __getattr__(self, item):
        try:
            return self[item]
        except KeyError:
            raise AttributeError(f"Attribute {item} not found")

    def __setattr__(self, key, value):
        self[key] = value


temp_timeframe = {"1h", "4h", "1d"}

valid_collections = {
    "binance_oi",
    "fear_greed",
    "global_long_short",
    "leaderboard",
    "liquidation_levels_threshold",
    "margin_lending_ratio",
    "p2p_premium",
    "previous_levels",
    "retail_vs_whale",
    "top_traders_avg_leverage_used",
    "top_traders_ls_acc",
    "top_traders_ls_pos",
    "true_retail",
    "twitter",
}


def get_one_hour_collection_name(coll_name: str) -> str:
    if coll_name not in valid_collections:
        return f"{coll_name}_1h"  # Use f-string for cleaner concatenation
    return coll_name


def construct_args(params, field_mapper, indicator, outer_keys=None):
    outer_keys = outer_keys or ["d"]
    # Convert dict params to DotDict (if needed)
    if isinstance(params, dict):
        params = DotDict(params)
    timeframe = params.timeframe if isinstance(params.timeframe, str) else params.timeframe.value
    return {
        "exchanges": params.exchange,
        "exchange": params.exchange[0],
        "symbol": params.coin,
        "timeframe": timeframe,
        "limit": params.limit if isinstance(params.limit, str) else params.limit.value,
        "startTime": round_down_timestamp(params.startTime, params.timeframe if isinstance(params.timeframe, str) else params.timeframe.value),
        "endTime": round_down_timestamp(params.endTime, params.timeframe if isinstance(params.timeframe, str) else params.timeframe.value),
        "indicator": indicator,
        "interval": INTERVALS[params.timeframe],
        "is_snapshot": False,
        "collection_interval_in_min": 1,
        "collection_name": get_one_hour_collection_name(COLLECTION[indicator]) if timeframe in temp_timeframe else COLLECTION[indicator],
        "field_mapper": field_mapper,
        "outer_keys": outer_keys,
        "timelist": get_time_list({"startTime": params.startTime, "endTime": params.endTime, "interval": INTERVALS[params.timeframe]}),
    }


def aggregate_exchange_nested_data(exchanges_data, outer_keys, args):
    """Aggregates nested exchange data based on timestamps and specified fields.

    Args:
        exchanges_data (list): List of exchange data, where each exchange is a list of timestamped entries.
        outer_keys (list): List of outer keys to aggregate (e.g., ['all', '0To100', ...]).
        args (dict): Configuration arguments including:
            - startTime (int): Start timestamp.
            - endTime (int): End timestamp.
            - interval (int): Time interval between data points.
            - aggregation_fields (list): List of inner fields to aggregate (e.g., ['buyVolume', 'sellVolume']).

    Returns:
        list: Aggregated data with timestamps and summed fields.

    """
    start_time, end_time, interval = (args["startTime"], args["endTime"], args["interval"])
    inner_fields = args.get("aggregation_fields", [])
    result = []
    pointers = [0] * len(exchanges_data)  # Track current position for each exchange

    while start_time <= end_time:
        # Initialize result data for the current timestamp
        result_data = None
        for exchange_idx, exchange_data in enumerate(exchanges_data):
            ptr = pointers[exchange_idx]

            # Skip if pointer is out of bounds
            if ptr >= len(exchange_data):
                continue

            entry = exchange_data[ptr]

            # Process entry if timestamp matches
            if entry["openDate"] == start_time:
                if result_data is None:
                    result_data = {"openDate": start_time, **{field: 0 for field in inner_fields}}
                for outer_key in outer_keys:
                    outer_data = entry.get(outer_key, {})
                    for inner_key in inner_fields:
                        result_data[inner_key] += outer_data.get(inner_key, 0)

                # Move pointer forward
                pointers[exchange_idx] += 1
        if result_data:
            result.append(result_data)
        start_time += interval
    return result


def aggregate_non_nested_data(exchanges_data, outer_keys, args):
    """Aggregates nested exchange data based on timestamps and specified fields.

    Args:
        exchanges_data (list): List of exchange data, where each exchange is a list of timestamped entries.
        outer_keys (list): List of outer keys to aggregate (e.g., ['all', '0To100', ...]).
        args (dict): Configuration arguments including:
            - startTime (int): Start timestamp.
            - endTime (int): End timestamp.
            - interval (int): Time interval between data points.
            - aggregation_fields (list): List of inner fields to aggregate (e.g., ['buyVolume', 'sellVolume']).

    Returns:
        list: Aggregated data with timestamps and summed fields.

    """
    start_time, end_time, interval = (args["startTime"], args["endTime"], args["interval"])
    result = []
    pointers = [0] * len(exchanges_data)  # Track current position for each exchange

    for exchange_data in exchanges_data:
        exchange_data.sort(key=lambda x: x["openDate"])

    while start_time <= end_time:
        # Initialize result data for the current timestamp
        result_data = {"openDate": start_time, **{field: 0 for field in outer_keys}}

        for exchange_idx, exchange_data in enumerate(exchanges_data):
            ptr = pointers[exchange_idx]
            # Skip if pointer is out of bounds
            if ptr >= len(exchange_data):
                continue

            entry = exchange_data[ptr]
            # Process entry if timestamp matches
            if entry["openDate"] == start_time:
                for outer_key in outer_keys:
                    result_data[outer_key] += entry.get(outer_key, 0)

                # Move pointer forward
                pointers[exchange_idx] += 1
        result.append(result_data)
        start_time += interval
    return result


def get_symbol(exchange, coin):
    coin = coin
    if exchange in ["binance", "phemex", "binancespot", "arkham", "arkhamspot"]:
        return f"{coin}usdt"
    elif exchange == "bitfinex":
        return f"t{coin}usd"
    elif exchange == "bitmex" and coin == "btc":
        return "xbtusd"
    else:
        return f"{coin}usd"


def to_str(v, key):
    if isinstance(v, Enum):
        return v.value
    if key == "bucket":
        return REVERSE_BUCKET[v]
    if key == "depth":
        return REVERSE_DEPTH[v]
    return str(v)


def class_to_dict(obj):
    result = {}
    for key, value in vars(obj).items():
        if isinstance(value, Enum):
            result[key] = value.value
        elif isinstance(value, list):
            result[key] = ",".join(to_str(v, key) for v in value)
        else:
            result[key] = value
    return result
