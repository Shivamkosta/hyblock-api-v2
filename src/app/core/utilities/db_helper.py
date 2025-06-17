import logging
import traceback

from motor.motor_asyncio import AsyncIOMotorClient

from src.app.core.constants import BINSIZE, INTERVAL, INTERVALS
from src.app.core.database import get_collection_instance
from src.app.core.enums import Database, Indicators
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.time_helper import get_utc_date, get_utc_timestamp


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
    timeframe_seconds = INTERVALS[args["timeframe"]]
    offset = args.get("collection_interval_in_second", 60)
    diff_seconds = int((get_utc_date(args["endTime"]) - get_utc_date(args["startTime"])).total_seconds())
    end_time = (args["endTime"] + timeframe_seconds - offset) if diff_seconds >= offset else args["endTime"]
    pipeline = {
        "$match": {
            "metaData.exchange": args["exchange"],
            "metaData.symbol": args["symbol"],
            "ts": {
                "$gte": get_utc_date(db_start_date),
                "$lte": get_utc_date(end_time),
                # "$lte": get_utc_date(args["endTime"]),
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
                    "$lte": get_utc_date(end_time),
                    # "$lte": get_utc_date(args["endTime"]),
                },
            }
        }

    return pipeline


async def get_db_data(args, db_start_date: int | None, db: AsyncIOMotorClient):
    try:
        if db_start_date is None:
            return []
        db_collection = db[Database.ANALYTICS_DATA.value][args["collection_name"]]
        pipeline = get_orderbook_pipeline(args, db_start_date) if args["indicator"] == Indicators.BID_ASK.value else get_pipeline(args, db_start_date)
        response = await db_collection.aggregate(pipeline).to_list(None)
        sorted_data = sorted(response[0]["data"], key=lambda x: x["_id"])
        if not sorted_data:
            return []
        if args.get("path") != "/v2/liquidation" and args.get("collection_interval_in_second", 60) < INTERVALS[args["timeframe"]]:
            last_data_ts = get_utc_timestamp(response[0]["last_item"][0]["ts"])
            required_end_time = args["endTime"] + INTERVALS[args["timeframe"]] - args.get("collection_interval_in_second", 60)
            if last_data_ts != required_end_time:
                sorted_data.pop()
        return sorted_data
    except Exception as e:
        logging.error(f"DB Fetch Error: {e}\n{traceback.format_exc()}")
        return raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


async def fetch_leaderboard_db_data(args, params):
    collection = await get_collection_instance(Database.BITMEX.value, args["collection_name"])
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
    collection = await get_collection_instance(Database.WBTC.value, args["collection_name"])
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


async def fetch_trollbox_db_data(args, params):
    collection = await get_collection_instance(Database.BITMEX.value, args["collection_name"])
    interval = INTERVAL[args["timeframe"]]
    if params.user != "all":
        match_query = {
            "_id": {
                "$gte": get_utc_date(args["startTime"]),
                "$lte": get_utc_date(args["endTime"]),
            },
            "user": params.user,
            "symbol": "XBTUSD",
        }
    else:
        match_query = {
            "_id": {
                "$gte": get_utc_date(args["startTime"]),
                "$lte": get_utc_date(args["endTime"]),
            },
            "symbol": "XBTUSD",
        }
    cursor = collection.aggregate(
        [
            {"$match": match_query},
            {"$project": {"timestamp": {"$toDate": "$_id"}, "user": 1, "size": 1, "symbol": 1}},
            {"$addFields": {"intervalTimestamp": {"$subtract": [{"$toLong": "$timestamp"}, {"$mod": [{"$toLong": "$timestamp"}, interval]}]}}},
            {"$group": {"_id": {"intervalTimestamp": "$intervalTimestamp", "user": "$user", "symbol": "$symbol"}, "totalSize": {"$sum": "$size"}}},
            {"$addFields": {"timestamp": "$_id.intervalTimestamp"}},
            {"$project": {"_id": 0, "timestamp": 1, "user": "$_id.user", "symbol": "$_id.symbol", "totalSize": 1}},
        ]
    )
    total_post = []
    while await cursor.fetch_next:
        document = cursor.next_object()
        total_post.append(document)
    return total_post
