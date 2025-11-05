import asyncio
import copy

from fastapi import BackgroundTasks, Request

from src.app.core.constants import exchange_mapping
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
from src.app.core.utilities.logger import logger
from src.app.core.utilities.redis_helper import get_redis_data, populate_redis

exceptions = {"/v2/bidAskRatioDiff", "/v2/asksIncreaseDecrease", "/v2/bidsIncreaseDecrease"}


async def get_data(request: Request, params, background_tasks: BackgroundTasks, aggregation_fields, resources: Resources):
    quote_field_mapper = {
        "bid": ("$last", 0),
        "ask": ("$last", 1),
        "bestBidPrice": ("$last", 2),
        "bestAskPrice": ("$last", 3),
        "max": ("$max", 4),
        "count": ("$sum", 5),
        "totalSpread": ("$sum", 6),
    }
    depth_inner_field_mapper = ["bid", "ask"]
    if request.scope["path"] == "/v2/bidsAskSpread":
        depth_inner_field_mapper = ["max", "total", "count"]
        outer_keys = None
    elif request.scope["path"] == "/v2/bestBidAsk":
        depth_inner_field_mapper = ["bestBidPrice", "bestAskPrice"]
        outer_keys = None
    else:
        outer_keys = params.depth
    depth_outer_fields_mapper = {depth: ("$last", idx) for idx, depth in enumerate(["depth1", "depth2", "depth5", "depth10", "depth20", "fullbook"])}

    args = construct_args(params, {}, Indicators.BID_ASK.value, outer_keys) | {
        "aggregation_fields": aggregation_fields,
        "quote_inner_field_mapper": quote_field_mapper,
        "depth_outer_fields_mapper": depth_outer_fields_mapper,
        "depth_inner_field_mapper": depth_inner_field_mapper,
    }
    if request.scope["path"] in exceptions:
        args["startTime"] -= args["interval"]

    # Fetch from Redis
    redis_promise = [get_redis_data({**args, "exchange": exchange, "symbol": get_symbol(exchange, params.coin)}, resources.redis) for exchange in params.exchange]
    redis_datas = await asyncio.gather(*redis_promise)

    # fetching the missing data from db
    db_data_promise = []
    for index, redis_data in enumerate(redis_datas):
        args["exchange"] = params.exchange[index]
        args["symbol"] = get_symbol(params.exchange[index], params.coin)
        db_start_date = find_first_missing_date(redis_data, args)
        db_data_promise.append(get_db_data({**args}, db_start_date, resources))
    db_datas = await asyncio.gather(*db_data_promise)

    # updating redis with new db data
    for index, db_data in enumerate(db_datas):
        background_tasks.add_task(populate_redis, {**args, "exchange": params.exchange[index], "symbol": get_symbol(params.exchange[index], params.coin)}, copy.deepcopy(db_data), resources.redis)

    # Merge redis and db data
    merged_data = [normalize_response(merge_db_redis_data(rd, db)) for rd, db in zip(redis_datas, db_datas)]
    agg_data = aggregate_orderbook(request, merged_data, outer_keys, args)

    if not agg_data:
        return sanitize_json_response([], args, False)

    if request.scope["path"] == "/v2/bidAskRatio":
        for idx, data in enumerate(agg_data):
            if data["bid"] + data["ask"] != 0:
                agg_data[idx]["bidAskRatio"] = (data["bid"] - data["ask"]) / (data["bid"] + data["ask"])
            else:
                agg_data[idx]["bidAskRatio"] = 0

    if request.scope["path"] == "/v2/bidAskDelta":
        for idx, data in enumerate(agg_data):
            agg_data[idx]["bidAskDelta"] = data["bid"] - data["ask"]

    if request.scope["path"] == "/v2/bidAskRatioDiff":
        prev_ratio = 0
        for idx, data in enumerate(agg_data):
            bid, ask = data["bid"], data["ask"]
            total = bid + ask
            ratio = (bid - ask) / total if total else 0
            agg_data[idx]["bidAskRatioDiff"] = ratio - prev_ratio if ratio else prev_ratio
            prev_ratio = ratio if ratio else prev_ratio
        agg_data.pop(0)

    if request.scope["path"] == "/v2/combinedBook":
        for idx, data in enumerate(agg_data):
            agg_data[idx]["combinedBook"] = data["bid"] + data["ask"]

    if request.scope["path"] == "/v2/asksIncreaseDecrease":
        prev_ask = 0
        for data in agg_data:
            current_ask = data["ask"]
            if current_ask == 0:
                data["asksIncreaseDecrease"] = prev_ask
            else:
                data["asksIncreaseDecrease"] = current_ask - prev_ask
            prev_ask = current_ask
        agg_data.pop(0)

    if request.scope["path"] == "/v2/bidsIncreaseDecrease":
        prev_ask = 0
        for data in agg_data:
            current_ask = data["bid"]
            if current_ask == 0:
                data["bidsIncreaseDecrease"] = prev_ask
            else:
                data["bidsIncreaseDecrease"] = current_ask - prev_ask
            prev_ask = current_ask
        agg_data.pop(0)

    if request.scope["path"] == "/v2/bidsAskSpread":
        for data in agg_data:
            data["avgSpread"] = data["total"] / data["count"] if data["count"] > 0 else 0

    if request.scope["path"] == "/v2/bestBidAsk":
        for data in agg_data:
            data["bestBid"] = data["bestBidPrice"]
            data["bestAsk"] = data["bestAskPrice"]
    background_tasks.add_task(
        logger,
        request,
        {**params.dict(), "exchange": [exchange_mapping.get(e, e) for e in params.exchange]},
        200,
        "Request successful",
    )
    return sanitize_json_response(agg_data, args, False)


def aggregate_orderbook(request, exchanges_data, outer_keys, args):
    start_time, end_time, interval = args["startTime"], args["endTime"], args["interval"]
    depth_keys = args["depth_inner_field_mapper"]
    is_spread_mode = request.scope["path"] == "/v2/bidsAskSpread"
    is_best_mode = request.scope["path"] == "/v2/bestBidAsk"

    result = []
    pointers = [0] * len(exchanges_data)

    while start_time <= end_time:
        result_data = None

        for i, exchange_data in enumerate(exchanges_data):
            if pointers[i] >= len(exchange_data):
                continue

            entry = exchange_data[pointers[i]]
            if entry["openDate"] != start_time:
                continue

            quote = entry.get("quoteLevel", {})
            if is_spread_mode:
                if result_data is None:
                    result_data = {"openDate": start_time, **{key: 0 for key in depth_keys}}
                current_max = result_data.get("max") or 0
                quote_max = quote.get("max") or 0
                result_data["max"] = max(current_max, quote_max)
                result_data["count"] += quote.get("count", 0)
                result_data["total"] += quote.get("totalSpread", 0)
            elif is_best_mode:
                if result_data is None:
                    result_data = {"openDate": start_time, **{key: 0 for key in depth_keys}}
                result_data["bestBidPrice"] += quote.get("bestBidPrice", 0)
                result_data["bestAskPrice"] += quote.get("bestAskPrice", 0)
            else:
                if result_data is None:
                    result_data = {"openDate": start_time, **{key: 0 for key in depth_keys}}
                for side in ("bid", "ask"):
                    first_val = entry.get(outer_keys[0], {}).get(side, 0)
                    second_val = entry.get(outer_keys[1], {}).get(side, 0) if len(outer_keys) > 1 else 0
                    result_data[side] += abs(first_val - second_val)

            pointers[i] += 1  # Move pointer forward if entry matched
        if result_data:
            result.append(result_data)
        start_time += interval

    return result
