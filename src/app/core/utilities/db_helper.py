import logging
import traceback

from src.app.core.constants import BINSIZE
from src.app.core.database import get_collection_instance
from src.app.core.enums import Dbs, Indicators
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.time_helper import get_utc_date


def get_pipeline(args, db_start_date: int):
    field_ops = args["field_mapper"]
    bin_size, unit = BINSIZE[args["timeframe"]]
    condition = get_condition(args, db_start_date)

    # Group stage: Transform field names while avoiding dot notation issues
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

    # Project stage: Exclude cases where key == 'd'
    project_stage = {
        f"{key}.{field}": f"${key}_{field}"
        for key in args["outer_keys"]
        if key != "d"  # 🔹 Exclude 'd'
        for field in field_ops
    }

    pipeline = [
        condition,
        {"$sort": {"ts": 1}},
        # {'$limit': limit},
        {"$group": group_stage},
    ]

    if project_stage:
        pipeline.append({"$project": project_stage})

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
        {"$group": group_stage},
        {"$project": project_stage},
    ]
    return pipeline


def get_condition(args, db_start_date: int):
    pipeline = {
        "$match": {
            "metaData.exchange": args["exchange"],
            "metaData.symbol": args["symbol"],
            "ts": {
                "$gte": get_utc_date(db_start_date),
                "$lte": get_utc_date(args["endTime"]),
            },
        }
    }
    if args["indicator"] == Indicators.PL.value:
        pipeline["$match"]["metaData.type"] = args["type"]

    if args["indicator"] in [Indicators.FNG.value, Indicators.UBR.value, Indicators.OKX_P2P]:
        pipeline = {
            "$match": {
                "ts": {
                    "$gte": get_utc_date(db_start_date),
                    "$lte": get_utc_date(args["endTime"]),
                },
            }
        }
    return pipeline


async def get_db_data(args, db_start_date: int | None):
    try:
        if db_start_date is None:
            return []
        db_collection = await get_collection_instance(Dbs.ANALYTICS_DATA.value, args["collection_name"])
        pipeline = get_orderbook_pipeline(args, db_start_date) if args["indicator"] == Indicators.BID_ASK.value else get_pipeline(args, db_start_date)
        return await db_collection.aggregate(pipeline).to_list(None)
    except Exception as e:
        logging.error(f"DB Fetch Error: {e}\n{traceback.format_exc()}")
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
