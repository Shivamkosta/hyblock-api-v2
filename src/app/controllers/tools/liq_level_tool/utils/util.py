import sys
from datetime import datetime, timezone
from decimal import Decimal

from aiohttp import ClientSession

from src.app.core.config import settings
from src.app.core.resource import Resources

coefficient_data_store = None
import heapq

leverage_map = {
    "100": "first",
    "50": "second",
    "25": "third",
}


def get_utc_date(date_in_second=None):
    if date_in_second:
        return datetime.fromtimestamp(date_in_second, tz=timezone.utc)
    return datetime.now(timezone.utc)


def get_utc_timestamp(date=None):
    if date:
        return date.timestamp()
    return int(datetime.now(timezone.utc).timestamp())


async def calculate_threshold(trade_data, empty_threshold, args, resources: Resources):
    bv = heapq.nlargest(210, trade_data["buyVolume"])
    sv = heapq.nlargest(210, trade_data["sellVolume"])
    trade_start_timestamp = args["startTime"]
    trade_start_date = get_utc_date(trade_start_timestamp - (trade_start_timestamp % 3600))
    empty_threshold.append({"_id": trade_start_date.timestamp(), "tier1": (bv[-1] + sv[-1]) / 2})
    dbo = resources.mongo["PRODUCTS_CONFIG"][f"liqlvl_{args['exchange']}_{args['coin']}_threshold"]
    await dbo.insert_one({"_id": trade_start_date, "tier1": (bv[-1] + sv[-1]) / 2})


async def get_threshold_list(args, resources: Resources):
    trade_start_timestamp = int(args["startTime"])
    trade_start_date = get_utc_date(trade_start_timestamp - (trade_start_timestamp % 3600))
    coll_name = f"liqlvl_{args['exchange']}_{args['coin']}_threshold"
    collection = resources.mongo["PRODUCTS_CONFIG"][coll_name]
    response = await collection.find(
        {"_id": {"$gte": trade_start_date, "$lte": get_utc_date(args["endTime"])}},
        {"tier1": 1},
    ).to_list(None)
    if response and response[0]["_id"].astimezone(timezone.utc) > trade_start_date:
        response[0]["_id"] = trade_start_date
    for threshold in response:
        threshold["_id"] = threshold["_id"].timestamp()
    return response


def mark_liquidation_candles(threshold_list, trade):
    threshold_list_index = 0
    min_bsvol = sys.maxsize
    max_bsvol = -sys.maxsize
    threshold = sys.maxsize

    # Loop over each trade entry
    for trade_index, open_date in enumerate(trade["x"]):
        # Align trade_data timestamp to hours only for comparison
        trade_hour = open_date - (open_date % 3600)

        # Move to the relevant threshold in the sorted list
        while threshold_list_index < len(threshold_list) - 1 and trade_hour > threshold_list[threshold_list_index]["_id"]:
            threshold_list_index += 1

        # Check if trade hour aligns with the current threshold hour
        if trade_hour == threshold_list[threshold_list_index]["_id"]:
            threshold = threshold_list[threshold_list_index]["tier1"]
        # Access and update buyVolume if condition is met
        if trade["buyVolume"][trade_index] >= threshold:
            trade["buyVolume"][trade_index] = -trade["buyVolume"][trade_index]
            min_bsvol = min(min_bsvol, abs(trade["buyVolume"][trade_index]))
            max_bsvol = max(max_bsvol, abs(trade["buyVolume"][trade_index]))

        # Access and update sellVolume if condition is met
        if trade["sellVolume"][trade_index] >= threshold:
            trade["sellVolume"][trade_index] = -trade["sellVolume"][trade_index]
            min_bsvol = min(min_bsvol, abs(trade["sellVolume"][trade_index]))
            max_bsvol = max(max_bsvol, abs(trade["sellVolume"][trade_index]))

    trade["min"] = min_bsvol
    trade["max"] = max_bsvol


def transform_trade_data(trade_list):
    if isinstance(trade_list, list):
        trade_list = trade_list[0]
    transformed_data = {
        "open": [],
        "low": [],
        "high": [],
        "close": [],
        "buyVolume": [],
        "sellVolume": [],
        "x": [],
    }
    for data in trade_list["data"]:
        transformed_data["open"].append(data["open"])
        transformed_data["low"].append(data["low"])
        transformed_data["high"].append(data["high"])
        transformed_data["close"].append(data["close"])
        transformed_data["buyVolume"].append(round(data["buyVolume"], 2))
        transformed_data["sellVolume"].append(round(data["sellVolume"], 2))
        transformed_data["x"].append(data["openDate"])
    trade_list["data"] = transformed_data
    return trade_list["data"]


def round_to_nearest(value, precision):
    return float(Decimal(value).quantize(Decimal(str(precision))))


def close_multiply_coefficient(trade_data, coefficient_data, args):
    global leverage_map
    trade_data["sv"] = []
    trade_data["lv"] = []
    sorted_coeff_list_short = []
    sorted_coeff_list_long = []

    for leverage, category in leverage_map.items():
        if leverage in args["leverage"]:
            if args["is_short_requested"]:
                sorted_coeff_list_short.append(coefficient_data["short"][coefficient_data["cat"][category]])
            if args["is_long_requested"]:
                sorted_coeff_list_long.append(coefficient_data["long"][coefficient_data["cat"][category]])
    sorted_coeff_list_short.sort()
    sorted_coeff_list_long.sort(reverse=True)
    size_factor = 14 / trade_data["max"]
    for index, close in enumerate(trade_data["close"]):
        if args["is_short_requested"] and trade_data["sellVolume"][index] < 0:
            trade_data["sv"].append(
                {
                    "l": [close * x for x in sorted_coeff_list_short],
                    "i": index,
                    "ti": index,
                    "s": round(abs(trade_data["sellVolume"][index]) * size_factor, 1),
                }
            )
        if args["is_long_requested"] and trade_data["buyVolume"][index] < 0:
            trade_data["lv"].append(
                {
                    "l": [close * x for x in sorted_coeff_list_long],
                    "i": index,
                    "ti": index,
                    "s": round(abs(trade_data["buyVolume"][index]) * size_factor, 1),
                }
            )


def get_level_duration(start_date, end_date):
    start_date = start_date
    end_date = end_date
    diff = end_date - start_date
    return diff / 60


async def get_coefficient():
    global coefficient_data_store
    if coefficient_data_store:
        return coefficient_data_store

    async with ClientSession() as session, session.get(f"{settings.coin_list_url}?toolId=liquidationleveltool&reqExchanges=bitmex,bybit,binance,phemex") as response:
        return await response.json()


def calculate(trade_data, args, result, path):
    trade_len = len(trade_data["close"])
    if args["is_short_requested"]:
        next_greater_index = [trade_len - 1] * trade_len
        find_candle_intersecting_candle_index(trade_data, next_greater_index, "sv")
        find_level_intersecting_candle_index(trade_data, next_greater_index, "sv", result, args, path)
    if args["is_long_requested"]:
        next_greater_index = [trade_len - 1] * trade_len
        find_candle_intersecting_candle_index(trade_data, next_greater_index, "lv")
        find_level_intersecting_candle_index(trade_data, next_greater_index, "lv", result, args, path)


def get_decimal_length(value):
    return len(str(value).split(".")[1]) if "." in str(value) else 0


def find_level_intersecting_candle_index(trade_data, next_greater_index, level_type, result, args, path):
    trade_len = len(trade_data["close"])
    vol_type = "buyVolume"
    side = "long"
    if level_type == "sv":
        vol_type = "sellVolume"
        side = "short"

    precision = 1
    for i in range(trade_len):
        precision = max(
            precision,
            get_decimal_length(trade_data["low"][i]),
            get_decimal_length(trade_data["high"][i]),
            get_decimal_length(trade_data["open"][i]),
            get_decimal_length(trade_data["close"][i]),
        )

    def comparator(value, traversed_index):
        if level_type == "sv":
            return value > trade_data["high"][traversed_index]
        elif level_type == "lv":
            return value < trade_data["low"][traversed_index]
        return False  # Fallback in case 'type' is not 'sv' or 'lv'

    trade_data[f"{level_type}Count"] = 0
    trade_data[f"{level_type}Size"] = 0
    for index in range(len(trade_data[level_type])):
        traversed_index = trade_data[level_type][index]["i"] + 1
        for i, value in enumerate(trade_data[level_type][index]["l"]):
            while traversed_index < trade_len:
                if comparator(value, traversed_index):
                    traversed_index = next_greater_index[traversed_index]
                    if traversed_index == trade_len - 1:
                        timestamp = trade_data["x"][-1]
                        creation_date = trade_data["x"][trade_data[level_type][index]["i"]]
                        if comparator(value, traversed_index):
                            size = abs(trade_data[vol_type][trade_data[level_type][index]["i"]])
                            if path == "/v2/liquidationLevels":
                                leverage_value = args["leverage"][i]
                                leverage_map = {
                                    "100": "high",
                                    "50": "medium",
                                    "25": "low",
                                }
                                leverage_label = leverage_map.get(leverage_value, str(leverage_value))
                                result.append(
                                    {
                                        "timestamp": timestamp,
                                        "creationDate": creation_date,
                                        "size": size,
                                        "price": round(value, precision + 1),
                                        "leverage": leverage_label,
                                        "side": side,
                                        "openDuration": int(get_level_duration(creation_date, timestamp)),
                                    }
                                )
                            trade_data[f"{level_type}Count"] += 1
                            trade_data[f"{level_type}Size"] += size
                        break
                else:
                    break

    return result


def find_candle_intersecting_candle_index(trade_data, next_greater_index, candle_type):
    stack = []
    trade_len = len(trade_data["close"])

    def comparator(trade_data, trade_index):
        if candle_type == "sv":
            return trade_data["high"][stack[-1]] <= trade_data["high"][trade_index]
        elif candle_type == "lv":
            return trade_data["low"][stack[-1]] >= trade_data["low"][trade_index]
        return False  # Fallback case, if type is not 'sv' or 'lv'

    # Iterate from the last trade index to the first
    for trade_index in range(trade_len - 1, -1, -1):
        # Remove elements from the stack that don’t satisfy the “greater” condition
        while stack and comparator(trade_data, trade_index):
            stack.pop()

        # If stack still has elements, set the next greater index
        if stack:
            next_greater_index[trade_index] = stack[-1]

        # Push current index onto the stack for the next iteration
        stack.append(trade_index)


def date_floor(date, timeframe_in_min):
    TWO = 2
    if timeframe_in_min == TWO:
        return datetime.fromtimestamp((int(date) - (int(date) % 60)) - 60)
    else:
        return datetime.fromtimestamp(int(date) - (int(date) % (timeframe_in_min * 60)))
