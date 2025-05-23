import logging
import traceback
from datetime import datetime, timedelta

from src.app.core.constants import BINSIZE, INTERVAL, INTERVALS, SNAPSHOT_BASE_PATH
from src.app.core.database import get_collection_instance
from src.app.core.enums import Dbs, Indicators
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.time_helper import get_utc_date


def get_pipeline(args, db_start_date: int):
    field_ops = args["field_mapper"]
    bin_size, unit = BINSIZE[args["timeframe"]]
    condition = get_condition(args, db_start_date)
    group_stage = {
        "_id": {
            "$dateTrunc": {
                "date": "$ts",
                "unit": unit,
                "binSize": bin_size,
            }
        },
        **{f"{key}_{field}" if key != "d" else field: {op: {"$arrayElemAt": [f"${key}", idx]}} for key in args["outer_keys"] for field, (op, idx) in field_ops.items()},
    }

    # Build project stage
    project_stage = {f"{key}.{field}": f"${key}_{field}" for key in args["outer_keys"] if key != "d" for field in field_ops}

    # Dynamically construct the data pipeline
    data_pipeline = [{"$group": group_stage}, {"$sort": {"ts": 1}}]
    if project_stage:
        data_pipeline.append({"$project": project_stage})  # Add only if not empty

    pipeline = [
        condition,
        {"$sort": {"ts": 1}},
        {
            "$facet": {
                "data": data_pipeline,
                "last_item": [
                    {"$sort": {"ts": -1}},
                    {"$limit": 1},
                ],
            }
        },
    ]

    return pipeline


def get_orderbook_pipeline(args, db_start_date):
    """Constructs the MongoDB aggregation pipeline for order book data."""
    bin_size, unit = BINSIZE[args["timeframe"]]
    condition = get_condition(args, db_start_date)
    quote_inner_field_mapper = args["quote_inner_field_mapper"]  # { "bid": ("$last", 0), "ask": ("$last", 1), ... }
    depth_outer_fields_mapper = args["depth_outer_fields_mapper"]  # {'depth1': ('$last', 0), 'depth2': ('$last', 1),...}
    depth_inner_field_mapper = args["depth_inner_field_mapper"]  # ['bid', 'ask']

    # 🔹 Group stage: Aggregate fields while avoiding dot notation issues
    group_stage = {
        "_id": {
            "$dateTrunc": {
                "date": "$ts",
                "unit": unit,
                "binSize": bin_size,
            }
        },
        # Aggregate depth fields
        **{
            f"{depth}_{field}": {
                depth_op: {
                    "$arrayElemAt": [
                        {"$arrayElemAt": ["$depth", idx]},
                        field_idx,
                    ]
                }
            }
            for depth, (depth_op, idx) in depth_outer_fields_mapper.items()
            for field_idx, field in enumerate(depth_inner_field_mapper)
        },
        # Aggregate quote-level fields
        **{f"quoteLevel_{field}": {op: {"$arrayElemAt": ["$quoteLevel", field_idx]}} for field, (op, field_idx) in quote_inner_field_mapper.items()},
    }

    # 🔹 Project stage: Restructure fields (skip if unnecessary)
    project_stage = {
        **{f"{depth}.{field}": f"${depth}_{field}" for depth in depth_outer_fields_mapper for field in depth_inner_field_mapper},
        **{f"quoteLevel.{field}": f"$quoteLevel_{field}" for field in quote_inner_field_mapper},
    }

    # Construct final pipeline
    pipeline = [
        condition,
        {"$sort": {"ts": 1}},
        # {"$group": group_stage},
        {
            "$facet": {
                "data": [{"$group": group_stage}, {"$sort": {"_id": 1}}, {"$project": project_stage}],
                "last_item": [
                    {"$sort": {"ts": -1}},
                    {"$limit": 1},
                ],
            }
        },
    ]
    return pipeline


def get_condition(args, db_start_date: int):
    global effective_seconds
    timeframe_seconds = INTERVALS[args["timeframe"]]
    collection_intervals = args.get("collection_intervals", {"1m"})
    offset = 60 if "m" in args["timeframe"] else 3600

    if args.get("path") in SNAPSHOT_BASE_PATH:
        if args["timeframe"] in collection_intervals:
            effective_seconds = 0
        elif args["timeframe"] == "1h" and not args.get("is_single_coll", False):
            effective_seconds = timeframe_seconds - offset
        elif args["timeframe"] == "15m" and args.get("is_single_coll", False):
            effective_seconds = timeframe_seconds - (offset * 5)
        elif args["timeframe"] == "1h" and args.get("is_single_coll", False):
            effective_seconds = timeframe_seconds + timeframe_seconds - 300
        else:
            effective_seconds = timeframe_seconds
    else:
        effective_seconds = INTERVALS[args["timeframe"]] - offset
    end_time = datetime.fromtimestamp(args["endTime"]) + timedelta(seconds=effective_seconds)
    pipeline = {
        "$match": {
            "metaData.exchange": args["exchange"],
            "metaData.symbol": args["symbol"],
            "ts": {
                "$gte": get_utc_date(db_start_date),
                "$lte": get_utc_date(int(end_time.timestamp())),
            },
        }
    }
    if args["indicator"] in [Indicators.PDL.value, Indicators.PWL.value, Indicators.PML.value, Indicators.LIQ_LLLA.value, Indicators.LIQ_LLSA.value]:
        pipeline["$match"]["metaData.type"] = args["type"]

    if args["indicator"] in [Indicators.FNG.value, Indicators.UBR.value, Indicators.OKX_P2P]:
        pipeline = {
            "$match": {
                "ts": {
                    "$gte": get_utc_date(db_start_date),
                    "$lte": get_utc_date(int(end_time.timestamp())),
                },
            }
        }

    return pipeline


async def get_db_data(args, db_start_date: int | None):
    global effective_seconds
    try:
        if db_start_date is None:
            return []
        db_collection = await get_collection_instance(Dbs.ANALYTICS_DATA.value, args["collection_name"])
        pipeline = get_orderbook_pipeline(args, db_start_date) if args["indicator"] == Indicators.BID_ASK.value else get_pipeline(args, db_start_date)
        response = await db_collection.aggregate(pipeline).to_list(None)
        sorted_data = sorted(response[0]["data"], key=lambda x: x["_id"])
        collection_intervals = args.get("collection_intervals", {"1m", "1h"})
        effective_seconds = INTERVALS[args["timeframe"]] - (60 if "m" in args["timeframe"] else 3600)
        if not sorted_data:
            return []
        if args["timeframe"].value not in collection_intervals and (args.get("path") not in {"/v2/liquidation"}):
            last_item = response[0]["last_item"][0]["ts"]
            if args.get("is_single_coll", False) and args["timeframe"] == "15m":
                return sorted_data

            elif int(last_item.timestamp()) - int(sorted_data[-1]["_id"].timestamp()) != effective_seconds:
                sorted_data.pop()
            else:
                return sorted_data

        return sorted_data
    except Exception as e:
        logging.error(f"DB Fetch Error: {e}\n{traceback.format_exc()}")
        return raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


async def fetch_leaderboard_db_data(args, params):
    collection = await get_collection_instance(Dbs.BITMEX.value, args["collection_name"])
    interval = INTERVAL[args["timeframe"]]
    if params.user != "all":
        match_query = {
            "_id": {
                "$gte": get_utc_date(args["startTime"]),
                "$lte": get_utc_date(args["endTime"]),
            }
        }
        cursor = collection.aggregate(
            [
                {"$match": match_query},
                {"$addFields": {"timestamp": {"$toDate": "$_id"}}},
                {"$addFields": {"intervalTimestamp": {"$subtract": [{"$toLong": "$timestamp"}, {"$mod": [{"$toLong": "$timestamp"}, interval]}]}}},
                {"$unwind": "$board"},
                {"$match": {"board.name": params.user}},
                {
                    "$group": {
                        "_id": {"intervalTimestamp": "$intervalTimestamp", "name": "$board.name"},
                        "profit": {"$first": {"$toDouble": {"$trim": {"input": {"$toString": "$board.profit"}, "chars": "NumberLong()"}}}},
                    }
                },
                {"$project": {"_id": 0, "timestamp": {"$toDate": "$_id.intervalTimestamp"}, "name": "$_id.name", "profit": 1}},
                {"$addFields": {"timestamp": {"$toLong": "$timestamp"}}},
                {"$sort": {"timestamp": 1}},
            ]
        )
    else:
        match_query = {
            "_id": {
                "$gte": get_utc_date(args["startTime"]),
                "$lte": get_utc_date(args["endTime"]),
            }
        }
        cursor = collection.aggregate(
            [
                {"$match": match_query},
                {"$addFields": {"intervalTimestamp": {"$subtract": [{"$toLong": "$_id"}, {"$mod": [{"$toLong": "$_id"}, interval]}]}}},
                {"$group": {"_id": "$intervalTimestamp", "total": {"$sum": "$total"}}},
                {"$project": {"_id": 1, "total": 1}},
                {"$sort": {"_id": 1}},
            ]
        )
    total_members = []
    while await cursor.fetch_next:
        document = cursor.next_object()
        total_members.append(document)
    return total_members


async def fetch_wbtc_db_data(args, params):
    collection = await get_collection_instance(Dbs.WBTC.value, args["collection_name"])
    interval = INTERVAL[args["timeframe"]]
    if params.member != "all":
        match_query = {
            "_id": {
                "$gte": get_utc_date(args["startTime"]),
                "$lte": get_utc_date(args["endTime"]),
            },
            "status": "completed",
            "merchantName": params.member,
        }
    else:
        match_query = {
            "_id": {
                "$gte": get_utc_date(args["startTime"]),
                "$lte": get_utc_date(args["endTime"]),
            },
            "status": "completed",
        }
    cursor = collection.aggregate(
        [
            {"$match": match_query},
            {"$addFields": {"timestamp": {"$toLong": "$_id"}}},
            {"$project": {"_id": 1, "timestamp": 1, "totalAmount": {"$cond": {"if": {"$eq": ["$status", "completed"]}, "then": {"$toDouble": "$amount"}, "else": 0}}, "merchantName": 1, "type": 1}},
            {
                "$group": {
                    "_id": {"timestamp": {"$subtract": ["$timestamp", {"$mod": ["$timestamp", interval]}]}, "type": "$type"},
                    "totalAmount": {"$sum": "$totalAmount"},
                    "merchantName": {"$first": "$merchantName"},
                }
            },
            {"$project": {"_id": 0, "timestamp": "$_id.timestamp", "totalAmount": 1, "merchantName": 1, "type": "$_id.type"}},
            {"$sort": {"timestamp": 1}},
        ]
    )
    total_members = []
    while await cursor.fetch_next:
        document = cursor.next_object()
        total_members.append(document)
    return total_members
