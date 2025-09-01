import re
from collections import deque
from datetime import timezone
from enum import Enum

from src.app.core.constants import COLLECTION, INTERVALS, REVERSE_BUCKET, REVERSE_DEPTH, exchange_mapping, valid_collections
from src.app.core.utilities.catalog_loader import CatalogLoader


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


def get_one_hour_collection_name(coll_name: str) -> tuple[int, str]:
    if coll_name not in valid_collections:
        return 3600, f"{coll_name}_1h"
    return 60, coll_name


normalize_lookback = 100


def construct_args(params, field_mapper, indicator, outer_keys=None):
    outer_keys = outer_keys or ["d"]
    # Convert dict params to DotDict (if needed)
    if isinstance(params, dict):
        params = DotDict(params)
    timeframe = params.timeframe if isinstance(params.timeframe, str) else params.timeframe.value
    collection_interval_in_second, collection_name = get_one_hour_collection_name(COLLECTION[indicator]) if timeframe in temp_timeframe else (60, COLLECTION[indicator])
    normalize = getattr(params, "normalize", "false")
    return {
        "exchanges": params.exchange,
        "exchange": params.exchange[0],
        "symbol": params.coin,
        "timeframe": timeframe,
        "limit": params.limit if isinstance(params.limit, str) else params.limit.value,
        "startTime": params.startTime if normalize == "false" else params.startTime - normalize_lookback * INTERVALS[params.timeframe],
        "endTime": params.endTime,
        "indicator": indicator,
        "interval": INTERVALS[params.timeframe],
        "is_snapshot": False,
        "sort": params.sort.value,
        "collection_interval_in_second": collection_interval_in_second,
        "collection_name": collection_name,
        "field_mapper": field_mapper,
        "outer_keys": outer_keys,
        "normalize_lookback": normalize_lookback,
        "original_start_time": params.startTime,
        "normalize": normalize,
    }


def aggregate_exchange_nested_data(exchanges_data, outer_keys, args):
    """
    Aggregates nested exchange data based on timestamps and specified fields.

    Args:
        exchanges_data (list): List of exchange data, where each exchange is a list of timestamped entries.
        outer_keys (list): List of outer keys to aggregate (e.g., ['all', '0To100', ...]).
        args (dict): Configuration arguments:
            - startTime (int): Start timestamp.
            - endTime (int): End timestamp.
            - interval (int): Time interval between data points.
            - aggregation_fields (list): Inner fields to aggregate (e.g., ['buyVolume', 'sellVolume']).

    Returns:
        list: Aggregated data per timestamp, only if at least one exchange contributes data.
    """
    start_time, end_time, interval = args["startTime"], args["endTime"], args["interval"]
    inner_fields = args.get("aggregation_fields", [])
    result = []
    pointers = [0] * len(exchanges_data)

    while start_time <= end_time:
        result_data = {"openDate": start_time, **{field: 0 for field in inner_fields}}
        matched = False

        for idx, exchange_data in enumerate(exchanges_data):
            ptr = pointers[idx]

            # Skip outdated entries
            while ptr < len(exchange_data) and exchange_data[ptr]["openDate"] < start_time:
                ptr += 1

            # If timestamp matches
            if ptr < len(exchange_data) and exchange_data[ptr]["openDate"] == start_time:
                matched = True
                entry = exchange_data[ptr]
                for outer_key in outer_keys:
                    outer_data = entry.get(outer_key, {})
                    for field in inner_fields:
                        result_data[field] += outer_data.get(field, 0)
                ptr += 1  # advance pointer after processing

            pointers[idx] = ptr

        if matched:
            result.append(result_data)

        start_time += interval
    return result


def aggregate_non_nested_data(exchanges_data, outer_keys, args):
    """
    Aggregates exchange data based on timestamps and specified fields.

    Args:
        exchanges_data (list): List of exchange datasets, each sorted by 'openDate'.
        outer_keys (list): Keys to aggregate (e.g., ['all', '0To100', ...]).
        args (dict): Must include 'startTime', 'endTime', and 'interval'.

    Returns:
        list: Aggregated data by timestamp, only for timestamps that had matching entries.
    """
    start_time, end_time, interval = args["startTime"], args["endTime"], args["interval"]
    result = []
    pointers = [0] * len(exchanges_data)

    while start_time <= end_time:
        result_data = {"openDate": start_time, **{key: 0 for key in outer_keys}}
        matched = False

        for i, data in enumerate(exchanges_data):
            ptr = pointers[i]
            while ptr < len(data) and data[ptr]["openDate"] < start_time:
                ptr += 1

            if ptr < len(data) and data[ptr]["openDate"] == start_time:
                matched = True
                for key in outer_keys:
                    value = data[ptr].get(key, 0)
                    result_data[key] += value if value is not None else 0
                ptr += 1

            pointers[i] = ptr

        if matched:
            result.append(result_data)

        start_time += interval

    return result


def get_symbol(exchange, coin, add_huobi_usdt=False):
    if add_huobi_usdt and exchange == "huobi":
        return f"{coin}usdt"
    else:
        if exchange in {"binance", "phemex", "binancespot", "arkham", "arkhamspot"}:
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
    if isinstance(obj, dict):
        return obj  # Already a dict

    if not hasattr(obj, "__dict__"):
        raise TypeError(f"class_to_dict() expects a class instance with __dict__, got {type(obj).__name__}")

    result = {}
    for key, value in vars(obj).items():
        if isinstance(value, Enum):
            result[key] = value.value
        elif isinstance(value, list):
            result[key] = ",".join(to_str(v, key) for v in value)
        else:
            result[key] = value
    return result


def get_default_exchanges(path):
    return ", ".join(list(CatalogLoader.get_catalog(request_type=path).keys()))


def accumulate_anchor(data, anchor_period, compute_delta_fn, output_keys, init_values=None, remove_keys=None, align_to_period=True):
    anchor_seconds = {"1h": 3600, "4h": 4 * 3600, "1d": 86400}
    period_seconds = anchor_seconds[anchor_period]

    last_anchor_time = None
    cumulative_values = init_values.copy() if init_values else {}

    for idx, entry in enumerate(data):
        open_time = entry.get("openDate")
        if open_time is None:
            continue

        # Align open_time to anchor period
        anchor_time = open_time - (open_time % period_seconds) if align_to_period else open_time

        if last_anchor_time is None or (open_time - last_anchor_time) >= period_seconds:
            # Reset cumulative values on anchor change
            cumulative_values = compute_delta_fn(entry, None)
            last_anchor_time = anchor_time
        else:
            # Accumulate
            deltas = compute_delta_fn(entry, cumulative_values)
            for key in output_keys:
                cumulative_values[key] += deltas.get(key, 0)

        # Update data
        for key in output_keys:
            entry[key] = cumulative_values.get(key, 0)

        # Optionally clean up unwanted keys
        if remove_keys:
            for key in remove_keys:
                entry.pop(key, None)
    return data


def normalize_data(data, args):
    max_seconds = args["normalize_lookback"] * INTERVALS[args["timeframe"]]
    original_start_time = args["original_start_time"]
    if not data:
        data = []
        return data
    fields = [item for item in data[0] if item != "openDate"]
    global_min_max = {}
    for field in fields:
        global_min_max[field] = {
            "max_deque": deque(),  # Stores index of max values
            "min_deque": deque(),  # Stores index of min values
        }
    result = []

    for idx, item in enumerate(data):
        current_step_data = item.copy()

        for field in fields:
            max_deque = global_min_max[field]["max_deque"]
            min_deque = global_min_max[field]["min_deque"]
            # Remove old indices from max deque
            while max_deque and (item["openDate"] - data[max_deque[0]]["openDate"]) > max_seconds:
                max_deque.popleft()

            # Maintain decreasing order in max deque
            while max_deque and data[max_deque[-1]][field] <= item[field]:
                max_deque.pop()
            max_deque.append(idx)

            # Remove old indices from min deque
            while min_deque and (item["openDate"] - data[min_deque[0]]["openDate"]) > max_seconds:
                min_deque.popleft()

            # Maintain increasing order in min deque
            while min_deque and data[min_deque[-1]][field] >= item[field]:
                min_deque.pop()
            min_deque.append(idx)
            max_val = data[max_deque[0]][field]
            min_val = data[min_deque[0]][field]
            if max_val == min_val:
                current_step_data[field] = 0.0
            else:
                # Normalize current value relative to min-max range
                current_step_data[field] = ((item[field] - min_val) / (max_val - min_val)) * 100
        if item["openDate"] >= original_start_time:
            result.append(current_step_data)
    return result


# def normalize_data(data, args):
#     lookback = args["normalize_lookback"]  # e.g., 100
#     original_start_time = args["original_start_time"]
#
#     # Get all fields except openDate
#     fields = [field for field in data[0] if field != "openDate"]
#     print("fields=============>>", fields)
#
#     result = []
#
#     for idx, item in enumerate(data):
#         current_step_data = item.copy()
#         # Only start normalizing once we have at least `lookback` points
#         if idx >= lookback - 1:
#             print("-------------------->>", idx, lookback-1, idx >= lookback - 1)
#             window = data[idx - lookback + 1 : idx + 1]  # slice lookback window
#
#             for field in fields:
#                 values = [d[field] for d in window if d[field] is not None]
#
#                 if not values:  # if all None
#                     current_step_data[field] = None
#                     continue
#
#                 min_val = min(values)
#                 max_val = max(values)
#                 print("===================>>", min_val, max_val, item[field], item['openDate'])
#                 if max_val == min_val:
#                     current_step_data[field] = 0.0
#                 else:
#                     current_step_data[field] = ((item[field] - min_val) / (max_val - min_val)) * 100
#
#         else:
#             # Before we have enough data, set None or 0
#             for field in fields:
#                 current_step_data[field] = None
#
#         if item["openDate"] >= original_start_time:
#             result.append(current_step_data)
#
#     return result


def sanitize_json_response(data, args, pop_last=True):
    if args["normalize"] == "true":
        data = normalize_data(data, args)
    exchanges = [exchange_mapping.get(e, e) for e in args.get("exchanges", [])]
    if isinstance(data, list) and args.get("sort") != "asc":
        data.reverse()
    if len(data) > args.get("limit"):
        data.pop() if pop_last else data.pop(0)
    return {"data": data, "metadata": {"exchanges": exchanges}}


def is_numeric(value):
    try:
        float(value)
        return True
    except (ValueError, TypeError):
        return False


def get_exchange_alias(exchange_value: str) -> str | None:
    for alias, full_name in exchange_mapping.items():
        if full_name == exchange_value:
            return alias
    return None


def replace_exchange_aliases(text: str) -> str:
    for alias, full_name in exchange_mapping.items():
        text = re.sub(rf"\b{re.escape(alias)}\b", full_name, text, flags=re.IGNORECASE)
    return text
