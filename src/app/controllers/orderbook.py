import asyncio
import copy

from fastapi import BackgroundTasks, HTTPException, Request

from src.app.core.enums import Indicators
from src.app.core.utilities.data_helper import (
    construct_args,
    find_first_missing_date,
    get_symbol,
    merge_db_redis_data,
    normalize_response,
)
from src.app.core.utilities.db_helper import get_db_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.redis_helper import get_redis_data, populate_redis

exceptions = {
    "/v2/bidAskRatioDiff",
    "/v2/asksIncreaseDecrease",
    "/v2/bidIncreaseDecrease",
}


async def get_data(
    request: Request, params, background_tasks: BackgroundTasks, aggregation_fields
):
    try:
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
        else:
            outer_keys = params.depth

        depth_outer_fields_mapper = {
            depth: ("$last", idx)
            for idx, depth in enumerate(
                ["depth1", "depth2", "depth5", "depth10", "depth20", "fullbook"]
            )
        }

        args = construct_args(params, {}, Indicators.BID_ASK.value, outer_keys) | {
            "aggregation_fields": aggregation_fields,
            "quote_inner_field_mapper": quote_field_mapper,
            "depth_outer_fields_mapper": depth_outer_fields_mapper,
            "depth_inner_field_mapper": depth_inner_field_mapper,
        }
        if request.scope["path"] in exceptions:
            args["startTime"] -= args["interval"]

        # Fetch from Redis
        redis_promise = [
            get_redis_data(
                {
                    **args,
                    "exchange": exchange,
                    "symbol": get_symbol(exchange, params.coin),
                }
            )
            for exchange in params.exchange
        ]
        redis_datas = await asyncio.gather(*redis_promise)

        # fetching the missing data from db
        db_data_promise = []
        for index, redis_data in enumerate(redis_datas):
            args["exchange"] = params.exchange[index]
            args["symbol"] = get_symbol(params.exchange[index], params.coin)
            db_start_date = find_first_missing_date(redis_data, args)
            db_data_promise.append(get_db_data({**args}, db_start_date))
        db_datas = await asyncio.gather(*db_data_promise)

        # updating redis with new db data
        for index, db_data in enumerate(db_datas):
            background_tasks.add_task(
                populate_redis,
                {
                    **args,
                    "exchange": params.exchange[index],
                    "symbol": get_symbol(params.exchange[index], params.coin),
                },
                copy.deepcopy(db_data),
            )

        # Merge redis and db data
        merged_data = [
            normalize_response(merge_db_redis_data(rd, db))
            for rd, db in zip(redis_datas, db_datas)
        ]
        agg_data = rectify_response(request, merged_data, outer_keys, args)

        if request.scope["path"] == "/v2/bidAskRatio":
            for idx, data in enumerate(agg_data):
                if data["bid"] + data["ask"] != 0:
                    agg_data[idx]["bidAskRatio"] = (
                        data["bid"] - data["ask"] / data["bid"] + data["ask"]
                    )
                else:
                    agg_data[idx]["bidAskRatio"] = 0
                del data["bid"], data["ask"]

        if request.scope["path"] == "/v2/bidAskDelta":
            for idx, data in enumerate(agg_data):
                agg_data[idx]["bidAskDelta"] = data["bid"] - data["ask"]
                del data["bid"], data["ask"]

        if request.scope["path"] == "/v2/bidAskRatioDiff":
            prev_ratio = 0
            for idx, data in enumerate(agg_data):
                bid, ask = data["bid"], data["ask"]
                total = bid + ask
                ratio = (bid - ask) / total if total else 0
                agg_data[idx]["bidAskRatioDiff"] = (
                    ratio - prev_ratio if ratio else prev_ratio
                )
                prev_ratio = ratio if ratio else prev_ratio
                del data["bid"], data["ask"]

        if request.scope["path"] == "/v2/combinedBook":
            for idx, data in enumerate(agg_data):
                agg_data[idx]["combinedBook"] = data["bid"] + data["ask"]
                del data["bid"], data["ask"]

        if request.scope["path"] == "/v2/asksIncreaseDecrease":
            prev_ask = 0
            for idx, data in enumerate(agg_data):
                current_ask = data["ask"]
                if current_ask == 0:
                    data["asks_increase_decrease"] = prev_ask
                else:
                    data["asks_increase_decrease"] = current_ask - prev_ask
                prev_ask = current_ask
            for data in agg_data:
                del data["ask"], data["bid"]

        if request.scope["path"] == "/v2/bidsIncreaseDecrease":
            prev_ask = 0
            for idx, data in enumerate(agg_data):
                current_ask = data["bid"]
                if current_ask == 0:
                    data["bids_increase_decrease"] = prev_ask
                else:
                    data["bids_increase_decrease"] = current_ask - prev_ask
                prev_ask = current_ask
            for data in agg_data:
                del data["ask"], data["bid"]

        if request.scope["path"] == "/v2/bidsAskSpread":
            for data in agg_data:
                data["avgSpread"] = (
                    data["total"] / data["count"] if data["count"] > 0 else 0
                )
                del data["total"], data["count"]

        if agg_data and agg_data[0]["openDate"] < params.startTime:
            agg_data.pop(0)

        return agg_data

    except HTTPException:
        raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )


def rectify_response(request, exchanges_data, outer_keys, args):
    start_time, end_time, interval = (
        args["startTime"],
        args["endTime"],
        args["interval"],
    )
    result = []
    pointers = [0] * len(exchanges_data)  # Track current position for each exchange

    while start_time <= end_time:
        # Initialize result data for the current timestamp
        result_data = {
            "openDate": start_time,
            **{key: 0 for key in args["depth_inner_field_mapper"]},
        }

        for exchange_idx, exchange_data in enumerate(exchanges_data):
            ptr = pointers[exchange_idx]

            # Skip if pointer is out of bounds
            if ptr >= len(exchange_data):
                continue

            entry = exchange_data[ptr]

            # Process entry if timestamp matches
            if entry["openDate"] == start_time:
                if request.scope["path"] == "/v2/bidsAskSpread":
                    result_data["max"] = max(
                        result_data.get("max", 0), entry["quoteLevel"].get("max", 0)
                    )
                    result_data["count"] += entry["quoteLevel"].get("count", 0)
                    result_data["total"] += entry["quoteLevel"].get("totalSpread", 0)
                else:
                    first_data = entry.get(outer_keys[0], {})
                    second_data = (
                        entry.get(outer_keys[1], {}) if len(outer_keys) > 1 else {}
                    )

                    bid_1 = first_data.get("bid", 0)
                    bid_2 = second_data.get("bid", 0)
                    ask_1 = first_data.get("ask", 0)
                    ask_2 = second_data.get("ask", 0)

                    result_data["bid"] += abs(bid_1 - bid_2)
                    result_data["ask"] += abs(ask_1 - ask_2)

                # Move pointer forward
                pointers[exchange_idx] += 1
        result.append(result_data)
        start_time += interval
    return result


# def rectify_response(request, exchanges_data, outer_keys, args):
#     start_time, end_time, interval = (
#         args["startTime"],
#         args["endTime"],
#         args["interval"],
#     )
#     result = []
#     pointers = [0] * len(exchanges_data)  # Track current position for each exchange
#
#     while start_time <= end_time:
#         # Initialize result data for the current timestamp
#         result_data = {
#             "openDate": start_time,
#             **{key: 0 for key in args["depth_inner_field_mapper"]},
#         }
#
#         for exchange_idx, exchange_data in enumerate(exchanges_data):
#             ptr = pointers[exchange_idx]
#
#             # Skip if pointer is out of bounds
#             if ptr >= len(exchange_data):
#                 continue
#
#             entry = exchange_data[ptr]
#
#             # Process entry if timestamp matches
#             if entry["openDate"] == start_time:
#                 if request.scope["path"] == "/v2/bidsAskSpread":
#                     result_data["max"] = max(
#                         result_data["max"], entry["quoteLevel"]["max"]
#                     )
#                     result_data["count"] += entry["quoteLevel"]["count"]
#                     result_data["total"] += entry["quoteLevel"]["totalSpread"]
#                 else:
#                     first_depth_outer_data = entry.get(
#                         outer_keys[0], {"ask": 0, "bid": 0}
#                     )
#                     if len(outer_keys) > 1:
#                         second_depth_outer_data = entry.get(
#                             outer_keys[1], {"ask": 0, "bid": 0}
#                         )
#                     else:
#                         second_depth_outer_data = {"ask": 0, "bid": 0}
#                     result_data["bid"] += abs(
#                         (
#                             first_depth_outer_data.get("bid")
#                             - second_depth_outer_data.get("bid")
#                         )
#                     )
#                     result_data["ask"] += abs(
#                         (
#                             first_depth_outer_data.get("ask")
#                             - second_depth_outer_data.get("ask")
#                         )
#                     )
#
#                 # Move pointer forward
#                 pointers[exchange_idx] += 1
#         result.append(result_data)
#         start_time += interval
#     return result
