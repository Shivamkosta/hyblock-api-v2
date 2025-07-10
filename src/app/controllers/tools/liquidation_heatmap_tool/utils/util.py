from dateutil.relativedelta import relativedelta
from fastapi import HTTPException

from src.app.core.constants import RELATIVE_SCALING_FACTOR, TIMEFRAME_MAPPING
from src.app.core.resource import Resources
from src.app.core.utilities.exception_helper import raise_http_exception


def find_extreme_highs_lows(data_list):
    highest_high = float("-inf")
    lowest_low = float("inf")
    for item in data_list:
        for index, val in enumerate(item["data"]["high"]):
            highest_high = max(highest_high, val)
            lowest_low = min(lowest_low, item["data"]["low"][index])
    return highest_high, lowest_low


def find_start_time(end_datetime, args):
    if "mth" in args["lookback"]:
        return end_datetime - relativedelta(months=int(args["lookback"].replace("mth", "").replace("m", "")))
    elif "m" in args["lookback"]:
        return end_datetime - relativedelta(months=int(args["lookback"].replace("m", "")))
    elif "d" in args["lookback"]:
        return end_datetime - relativedelta(days=int(args["lookback"].replace("d", "")))
    elif "h" in args["lookback"]:
        return end_datetime - relativedelta(hours=int(args["lookback"].replace("h", "")))
    elif "y" in args["lookback"]:
        return end_datetime - relativedelta(years=int(args["lookback"].replace("yr", "").replace("y", "")))
    return None


def round_down(number, nearest):
    return number - (number % nearest)


def round_up(number, nearest):
    return number - (number % nearest) + nearest


def prepare_bucket_list(start_bucket, end_bucket, args):
    """
    Generate a descending list of price buckets between rounded high and low bounds.

    Parameters:
        start_bucket (float): The lowest observed value.
        end_bucket (float): The highest observed value.
        args (dict): Configuration dictionary containing:
            - 'bucketSize' (float): Size of each bucket step.
            - 'roundCnt2' (int): Decimal precision for rounding.

    Returns:
        list[float]: List of bucket values from high to low.
    """
    bucket_size = args["bucketSize"]
    round_cnt = args["roundCnt2"]
    bucket_range = 10000
    # Round bounds
    lowest = round_down(start_bucket, bucket_size)
    highest = round_up(end_bucket, bucket_size)
    bucket_list = []
    i = 0
    temp = highest
    while temp >= lowest:
        if i > bucket_range:
            return []
        bucket_list.append(round(temp, round_cnt))
        temp -= bucket_size
        i += 1
        # with open("bucket_list.txt", "w") as file:
        #     file.write("\n".join(str(x) for x in bucketList))
    return bucket_list


def calculate_alt_bucket_sizes(args):
    timeframe = TIMEFRAME_MAPPING[args["lookback"]]
    temp_bucket = (args["highest_y"] - args["lowest_y"]) * 0.04 if timeframe == "1" else (args["highest_y"] - args["lowest_y"]) * 0.02
    rounded_val = round(temp_bucket, args["roundCnt"])
    return round((args["highest_y"] - args["lowest_y"]) * 0.1, args["roundCnt"]) if rounded_val == 0 else rounded_val


async def update_bucket_size_db(args, bucket_config, LIQ_CONFIG, db):
    try:
        SIX = 6
        temp_bucket = calculate_alt_bucket_sizes(args)
        if args["coin"] not in bucket_config:
            bucket_config[args["coin"]] = {}
        bucket_config[args["coin"]][f"bucket_size_{args['timeframe'].replace('m', '')}"] = temp_bucket
        if len(bucket_config[args["coin"]]) == SIX:
            collection = db["SETTINGS"]["products_coin_list"]
            await collection.update_one(
                {"_id": "liquidationHeatmaptool"},
                {
                    "$set": {
                        "backend_config": {
                            "bucket_config": bucket_config,
                            "liq_config": LIQ_CONFIG,
                        }
                    }
                },
            )
    except HTTPException:
        raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )


def find_precision(args):
    low_decimals = len(str(args["lowest_y"]).split(".")[1]) if isinstance(args["lowest_y"], float) else 0
    high_decimals = len(str(args["highest_y"]).split(".")[1]) if isinstance(args["highest_y"], float) else 0
    return max(low_decimals, high_decimals)


async def get_bucket_size(args, bucket_config, LIQ_CONFIG, resources: Resources):
    try:
        args["roundCnt"] = find_precision(args)
        if not bucket_config.get(args["coin"]) or not bucket_config.get(args["coin"], {}).get(f"bucket_size_{args['timeframe'].replace('m', '')}"):
            await update_bucket_size_db(args, bucket_config, LIQ_CONFIG, resources.mongo)
        args["bucketSize"] = bucket_config[args["coin"]][f"bucket_size_{args['timeframe'].replace('m', '')}"]
    except HTTPException:
        raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )


def adjust_extremes(low_coeff, high_coeff, highest_y, lowest_y):
    high_price = highest_y * high_coeff
    low_price = lowest_y * low_coeff
    return high_price, low_price


def find_bucket_index(arr, target, bucket_size):
    low, high = 0, len(arr) - 1
    while low <= high:
        mid = (low + high) // 2
        if arr[mid] < target < (arr[mid] + bucket_size):
            return mid
        elif target > arr[mid]:
            high = mid - 1
        else:
            low = mid + 1
    return -1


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


def add_liquidation_values(trade_data, params, LIQ_CONFIG):
    liq_types = ["long", "short"]

    for exchange_wise_data in trade_data:
        exchange_wise_data["data"]["long"] = []
        exchange_wise_data["data"]["short"] = []
        exchange_wise_data["data"]["long_ti"] = []
        exchange_wise_data["data"]["short_ti"] = []

        for index, value in enumerate(exchange_wise_data["data"]["close"]):
            for liq_type in liq_types:
                # Use list comprehension for lev_data
                lev_data = [LIQ_CONFIG[params["coin"]][exchange_wise_data["exchange"]][liq_type][lev] * value for lev in exchange_wise_data["liq_type_arr"]]
                exchange_wise_data["data"][liq_type].append(lev_data)
                exchange_wise_data["data"][liq_type + "_ti"].append([index] * len(exchange_wise_data["liq_type_arr"]))  # Generalized list size


def find_candle_intersecting_candle_index(trade_data, next_greater_index, candle_type):
    stack = []
    trade_len = len(trade_data["close"])

    def comparator(trade_data, trade_index):
        if candle_type == "sv":
            return trade_data["high"][stack[-1]] <= trade_data["high"][trade_index]
        elif candle_type == "lv":
            return trade_data["low"][stack[-1]] >= trade_data["low"][trade_index]
        return False  # Fallback case, in case type is not 'sv' or 'lv'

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


# Define a comparator function based on 'level_type' to check for intersection
def comparator(price, traversed_index, level_type, trade_data):
    if level_type == "short":
        return price > trade_data["high"][traversed_index]
    elif level_type == "long":
        return price < trade_data["low"][traversed_index]
    return False


lvg_mapper = {"l1": 0, "l2": 1, "l3": 2, "l4": 3, "l5": 4}


def find_level_intersecting_candle_index(trade_data, next_greater_index, level_type, args, result):
    vol_type = "buyVolume"
    if level_type == "short":
        vol_type = "sellVolume"
    ohlc_trade = args["ohlcgraph_trade_data"]["data"]
    ohlc_len = len(ohlc_trade["x"])
    lvg_set = {lvg_mapper[lvg] for lvg in args["leverage"]}
    for trade in trade_data:
        scaling_factor = RELATIVE_SCALING_FACTOR[trade["exchange"]]
        if args["scaling"] == "max":
            scaling_factor = 1
        for index, level_prices in enumerate(trade["data"][level_type]):
            for liq_lvl_idx, liq_price in enumerate(level_prices):
                if liq_lvl_idx not in lvg_set:
                    continue
                target_buckt_index = find_bucket_index(args["resultant_y"], liq_price, args["bucketSize"])
                bucket_price = args["resultant_y"][target_buckt_index]
                traversed_index = trade["data"]["ohlc_indexes"][index] + 1
                while traversed_index < ohlc_len:
                    if comparator(bucket_price, traversed_index, level_type, ohlc_trade):
                        # Bucket is not intersecting
                        traversed_index = next_greater_index[traversed_index]
                        # Final check if we've reached the last candle
                        if traversed_index == ohlc_len - 1:
                            result[target_buckt_index]["size"] += trade["data"][vol_type][index] / scaling_factor
                            break
                    else:
                        # Stop looping on ohlc_trade once bucket is intersected.
                        break


def mark_candle_with_respective_ohlc_candle(trade_data, args):
    ohlc_trade = args["ohlcgraph_trade_data"]["data"]
    for trade in trade_data:
        ohlc_index = 0
        ohlc_length = len(ohlc_trade["x"])
        trade_length = len(trade["data"]["x"])
        trade_index = 0
        trade["data"]["ohlc_indexes"] = [ohlc_length - 1] * len(trade["data"]["x"])
        while ohlc_index < ohlc_length and trade_index < trade_length:
            trade["data"]["ohlc_indexes"][trade_index] = ohlc_index
            if trade["data"]["x"][trade_index] < ohlc_trade["x"][ohlc_index]:
                trade_index += 1
            elif trade["data"]["x"][trade_index] > ohlc_trade["x"][ohlc_index]:
                ohlc_index += 1
            else:
                trade_index += 1
                ohlc_index += 1
