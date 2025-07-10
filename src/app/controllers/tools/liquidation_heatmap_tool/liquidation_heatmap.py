import asyncio
import json
from datetime import datetime, timezone

from aiohttp import ClientSession
from fastapi import BackgroundTasks, HTTPException, Request

from src.app.controllers.indicators.klines import trade_data as get_trade_data
from src.app.controllers.tools.liquidation_heatmap_tool.utils.util import (
    add_liquidation_values,
    adjust_extremes,
    find_candle_intersecting_candle_index,
    find_extreme_highs_lows,
    find_level_intersecting_candle_index,
    find_precision,
    find_start_time,
    get_bucket_size,
    mark_candle_with_respective_ohlc_candle,
    prepare_bucket_list,
    transform_trade_data,
)
from src.app.core.config import settings
from src.app.core.constants import INTERVALS, LOOKBACK_MAPPER, exchange_mapping
from src.app.core.redis1 import startup_redis_client
from src.app.core.resource import Resources
from src.app.core.utilities.data_helper import get_symbol
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.logger import logger
from src.app.core.utilities.time_helper import get_time_list


def get_expiry_duration_sec(args):
    current_timestamp = datetime.now(timezone.utc).timestamp()
    next_timestamp = (current_timestamp - (current_timestamp % INTERVALS[LOOKBACK_MAPPER[args["lookback"]]])) + INTERVALS[LOOKBACK_MAPPER[args["lookback"]]]
    return int(next_timestamp - current_timestamp)


async def fetch_config():
    async with (
        ClientSession() as session,
        session.get(f"{settings.coin_list_url}?toolId=liquidationHeatmaptool") as response,
    ):
        return await response.json()


async def get_from_cache(args, event, resources: Resources):
    FIVE = 5
    if len(args["leverage"]) == FIVE and event["queryStringParameters"].get("timestamp") is None:
        key, lock_key = get_redis_keys(args)
        args["redis_key"] = key
        redis = resources.redis

        # Use asyncio.gather to parallelize getting cached data and lock TTL
        cached_data, lock_duration = await asyncio.gather(redis.get(key), redis.ttl(lock_key))
        # Return cached data if it exists
        if cached_data:
            return json.loads(cached_data)
        # If lock is not set (-2 means no key, -1 means no expiration)
        if lock_duration in [-2, -1]:
            # Set a lock for 8 seconds to prevent concurrent calculations
            await redis.set(name=lock_key, value="", ex=8)
            return None
        else:
            # Wait for the calculation to complete
            await asyncio.sleep(lock_duration + 2)
            # Re-check the cache after waiting
            cached_data = await redis.get(key)
            return json.loads(cached_data) if cached_data else None
    else:
        # we are only caching those req which does not have timestamp (current time) and have all the leverage
        return None


def get_redis_keys(args):
    key = f"{''.join(sorted(args['exchanges']))}_{args['coin']}_{args['lookback']}_{args['scaling']}_{args['ohlcgraph']}"
    return key, key + "lock"


async def get_coefficient():
    return await asyncio.gather(fetch_config(), startup_redis_client())


async def fetch_data(args, background_tasks, LIQ_CONFIG, bucket_config, resources: Resources):
    args["timeframe"] = LOOKBACK_MAPPER[args["lookback"]]
    args["endTime"] = datetime.fromtimestamp(args["timestamp"], tz=timezone.utc)
    args["startTime"] = find_start_time(args["endTime"], args)
    args["endTime"] = int(args["endTime"].timestamp())
    args["startTime"] = int(args["startTime"].timestamp())
    args["interval"] = INTERVALS[args["timeframe"]]
    args["outer_keys"] = args.get("outer_keys") or ["d"]
    args["timelist"] = get_time_list({"startTime": args["startTime"], "endTime": args["endTime"], "interval": INTERVALS[args["timeframe"]]})

    exchanges = args["exchange"].split(",")
    exchange_symbol_map = {exchange.strip(): get_symbol(exchange.strip(), args.get("coin")) for exchange in exchanges}
    args["symbol_map"] = exchange_symbol_map
    trade_data = await asyncio.gather(*[get_trade_data({**args, "exchange": exchange, "symbol": symbol}, background_tasks, resources, "heatmap") for exchange, symbol in exchange_symbol_map.items()])
    for data in trade_data:
        transform_trade_data(data)

    trade_data_index = 0
    lowest_x = float("inf")
    highest_x = float("-inf")
    highest_y = float("-inf")
    lowest_y = float("inf")
    highest_coeff = 0
    lowest_coeff = 1
    _global_lowest_of_low = float("inf")
    _global_highest_of_high = float("-inf")
    _open_val = 0
    float_length = 0
    ohlcgraph = {"binancestable": "binance", "bybitcoinmargin": "bybit"}.get(args.get("ohlcgraph"), args.get("ohlcgraph"))
    for exchange in exchanges:
        if ohlcgraph == exchange:
            args["ohlcgraph_trade_data"] = trade_data[trade_data_index]
        trade_data[trade_data_index]["exchange_x_index"] = 0
        trade_data[trade_data_index]["exchange"] = exchange

        liq_type_arr = [
            *sorted(
                LIQ_CONFIG[args["coin"]][exchange]["long"].keys(),
                key=int,
                reverse=True,
            ),
        ]
        trade_data[trade_data_index]["liq_type_arr"] = liq_type_arr
        lowest_x = min(lowest_x, trade_data[trade_data_index]["data"]["x"][0])  # _min_timestamp    match
        highest_x = max(highest_x, trade_data[trade_data_index]["data"]["x"][-1])  # _max_timestamp match

        temp_highest_y, temp_lowest_y = find_extreme_highs_lows(
            trade_data,
        )
        highest_y = max(highest_y, temp_highest_y)
        lowest_y = min(lowest_y, temp_lowest_y)
        highest_coeff = max(highest_coeff, LIQ_CONFIG[args["coin"]][exchange]["short"][liq_type_arr[4]])  # short_coeff_list
        lowest_coeff = min(lowest_coeff, LIQ_CONFIG[args["coin"]][exchange]["long"][liq_type_arr[4]])  # long_coeff_list
        for data in trade_data:
            if float_length == 0:
                _min_val = max(data["data"]["low"])
                float_length = len(str(_min_val).split(".")[1]) if "." in str(_min_val) else 1

            _global_lowest_of_low = min(min(data["data"]["low"]) * lowest_coeff, _global_lowest_of_low)
            _global_highest_of_high = max(_global_highest_of_high, max(data["data"]["high"]) * highest_coeff)
            if ohlcgraph == exchange:
                _open_val = data["data"]["open"][0]

        trade_data_index = trade_data_index + 1
    args["highest_y"] = _global_highest_of_high  # _global_highest_of_high
    args["lowest_y"] = _global_lowest_of_low  # _global_lowest_of_low
    if args["coin"] in ["eth", "btc"]:
        args["bucketSize"] = bucket_config[args["coin"]][f"bucket_size_{args['timeframe'].replace('m', '')}"]
    else:
        await get_bucket_size(args, bucket_config, LIQ_CONFIG, resources)
    args["roundCnt2"] = float_length + 2
    add_liquidation_values(trade_data, args, LIQ_CONFIG)  # find ll, sl

    for i, data in enumerate(trade_data):
        if data["exchange"] == args["ohlcgraph"]:
            trade_data[i], trade_data[-1] = trade_data[-1], trade_data[i]
            break

    high_price, low_price = adjust_extremes(lowest_coeff, highest_coeff, highest_y, lowest_y)
    if args["coin"] in ["eth", "btc"]:
        startBucket = round(int(low_price * 0.97) / args["bucketSize"]) * args["bucketSize"]  # priceBucketSize
        endBucket = round(int(high_price * 1.03) / args["bucketSize"]) * args["bucketSize"]
    else:
        startBucket = round(low_price * 0.97, args["roundCnt2"])
        endBucket = round(high_price * 1.03, args["roundCnt2"])

    args["resultant_x"] = list(range(lowest_x, highest_x + 60, 60))
    args["resultant_y"] = prepare_bucket_list(startBucket, endBucket, args)
    if len(args["resultant_y"]) == 0:
        return

    highest_high_index_in_bucket = 0
    last_candle_low_index = 0

    # First loop to find highest_high_index_in_bucket
    for i, current_value in enumerate(args["resultant_y"]):
        if current_value < highest_y <= (current_value + args["bucketSize"]):
            highest_high_index_in_bucket = i
            break

    for _, current_value in enumerate(args["resultant_y"]):  # `_` replaces `i` since it's unused
        if current_value < args["ohlcgraph_trade_data"]["data"]["high"][-1] <= (current_value + args["bucketSize"]):
            break

    for i in range(highest_high_index_in_bucket, len(args["resultant_y"])):
        current_value = args["resultant_y"][i]
        if current_value < lowest_y <= (current_value + args["bucketSize"]):
            break

    for i in range(highest_high_index_in_bucket, len(args["resultant_y"])):
        current_value = args["resultant_y"][i]
        if current_value < args["ohlcgraph_trade_data"]["data"]["low"][-1] <= (current_value + args["bucketSize"]):
            last_candle_low_index = i
            break

    timestamp = args["resultant_x"][-1]
    decimal_place = find_precision(args) + 1

    result = [
        {"timestamp": timestamp, "startingPrice": price, "endingPrice": round(price + args["bucketSize"], decimal_place), "size": 0, "side": "short" if i <= last_candle_low_index else "long"}
        for i, price in enumerate(args["resultant_y"])
    ]

    next_greater_index = [len(args["ohlcgraph_trade_data"]["data"]["high"]) - 1] * len(args["ohlcgraph_trade_data"]["data"]["high"])
    mark_candle_with_respective_ohlc_candle(trade_data, args)
    find_candle_intersecting_candle_index(args["ohlcgraph_trade_data"]["data"], next_greater_index, "sv")
    find_level_intersecting_candle_index(trade_data, next_greater_index, "short", args, result)
    next_greater_index = [len(args["ohlcgraph_trade_data"]["data"]["high"]) - 1] * len(args["ohlcgraph_trade_data"]["data"]["high"])
    find_candle_intersecting_candle_index(args["ohlcgraph_trade_data"]["data"], next_greater_index, "lv")
    find_level_intersecting_candle_index(trade_data, next_greater_index, "long", args, result)

    if args.get("redis_key"):
        duration = get_expiry_duration_sec(args)
        redis = resources.redis
        await redis.set(name=args["redis_key"], value=json.dumps(result), ex=duration)
    return result


async def get_data(request: Request, params, background_tasks: BackgroundTasks, resources: Resources):
    try:
        background_tasks.add_task(logger, request, params, 200)
        params = params.model_dump()
        resp = await get_coefficient()
        LIQ_CONFIG = resp[0]["backend_config"]["liq_config"]
        bucket_config = resp[0]["backend_config"]["bucket_config"]
        field_mapper = {"open": ("$first", 0), "high": ("$max", 1), "low": ("$min", 2), "close": ("$last", 3), "buyVolume": ("$sum", 5), "sellVolume": ("$sum", 6)}
        exchange = ",".join(params["exchange"])
        coin = params["coin"].lower()
        lookback = params["lookback"].value
        leverage = params["leverage"]
        scaling = params["scaling"].value
        timestamp = params["timestamp"]
        ohlcgraph = params["ohlcgraph"]

        args = {
            "exchange": exchange,
            "coin": coin,
            "lookback": lookback,
            "leverage": leverage,
            "scaling": scaling,
            "timestamp": timestamp,
            "ohlcgraph": ohlcgraph,
            "field_mapper": field_mapper,
            "collection_name": "trade",
            "indicator": "TRADE",
        }
        result = await fetch_data(args, background_tasks, LIQ_CONFIG, bucket_config, resources)
        exchange = args.get("exchange", "")
        exchange_list = [e.strip() for e in exchange.split(",") if e.strip()]
        transformed_exchanges = [exchange_mapping.get(ex, ex) for ex in exchange_list]
        return {"data": result, "metadata": {"exchanges": transformed_exchanges}}

    except HTTPException:
        raise raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
