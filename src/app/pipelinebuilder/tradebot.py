from src.app.core.constants import BINSIZE


def get_trade_bot_range_pipeline(symbol: str, indicator_pipeline: list, field_index: int, data_type: str, timeframe: str) -> None:
    # Match stage
    stage = {
        "$match": {
            "metaData.symbol": symbol,
            "metaData.exchange": "binance"
        }
    }
    indicator_pipeline.append(stage)

    # Group stage
    stage = {
        "$group": {
            "_id": {
                "ts": {
                    "$dateTrunc": {
                        "date": "$ts",
                        "unit": BINSIZE[timeframe][1],
                        "binSize": BINSIZE[timeframe][0]  # Your provided mapping
                    }
                }
            },
            "value": {
                "$sum": {
                    "$arrayElemAt": ["$d", field_index]
                }
            }
        }
    }
    indicator_pipeline.append(stage)

    # Further stage depending on data_type
    if data_type != "outlier":
        stage = {
            "$group": {
                "_id": None,
                "min": {"$min": "$value"},
                "max": {"$max": "$value"}
            }
        }
        indicator_pipeline.append(stage)
    else:
        stage = {
            "$sort": {
                "_id.ts": 1  # Directly use 1 for ascending sort
            }
        }
        indicator_pipeline.append(stage)
