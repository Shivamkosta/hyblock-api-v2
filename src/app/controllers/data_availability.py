import asyncio
import logging
import traceback

from fastapi import BackgroundTasks, HTTPException

from src.app.core.constants import API_COLLECTION
from src.app.core.database import get_collection_instance
from src.app.core.enums import Dbs
from src.app.core.utilities.catalog_loader import CatalogLoader
from src.app.core.utilities.exception_helper import raise_http_exception


async def get_api_data_availability(endpoint_name, exchanges, symbols, collection=None):
    try:
        availability_tasks = []

        # Special cases with dual collections
        dual_collection_map = {
            "whalePositionDominance": ("top_traders_ls_pos", "top_traders_ls_acc"),
            "traderSentimentGap": ("true_retail", "top_traders_ls_acc"),
        }

        # Case 1: If endpoint uses two collections
        if endpoint_name in dual_collection_map:
            col_1_name, col_2_name = dual_collection_map[endpoint_name]
            col_1 = await get_collection_instance(Dbs.ANALYTICS_DATA, col_1_name)
            col_2 = await get_collection_instance(Dbs.ANALYTICS_DATA, col_2_name)

            for exchange, symbol in zip(exchanges, symbols):
                for collection in (col_1, col_2):
                    availability_tasks.append(
                        collection.find({"metaData.symbol": symbol, "metaData.exchange": exchange}, {"ts": 1, "metaData.symbol": 1, "metaData.exchange": 1, "_id": 0})
                        .sort("ts", 1)
                        .limit(1)
                        .to_list(length=1)
                    )

        # Case 2: Other static endpoints
        elif endpoint_name in {"leaderboardNotionalProfit", "leaderboardROEProfit", "stablecoinPremiumP2P", "userBotRatio"}:
            db_collection = await get_collection_instance(Dbs.ANALYTICS_DATA, collection)
            availability_tasks.append(db_collection.find({}, {"ts": 1, "_id": 0}).sort("ts", 1).limit(1).to_list(length=1))

        # Case 3: wbtcMintBurn
        elif endpoint_name == "wbtcMintBurn":
            db_collection = await get_collection_instance(Dbs.WBTC, collection)
            availability_tasks.append(db_collection.find({}, {"_id": 1}).sort("_id", 1).limit(1).to_list(length=1))

        # Case 4: Default - single collection for each exchange/symbol
        else:
            db_collection = await get_collection_instance(Dbs.ANALYTICS_DATA, collection)
            for exchange, symbol in zip(exchanges, symbols):
                availability_tasks.append(
                    db_collection.find({"metaData.symbol": symbol, "metaData.exchange": exchange}, {"ts": 1, "metaData.symbol": 1, "metaData.exchange": 1, "_id": 0})
                    .sort("ts", 1)
                    .limit(1)
                    .to_list(length=1)
                )

        db_results = await asyncio.gather(*availability_tasks)
        flat_results = [item[0] for item in db_results if item]

        # Filter smallest ts for each exchange (for dual collections)
        if endpoint_name in dual_collection_map:
            min_ts_per_exchange = {}
            for item in flat_results:
                exchange = item["metaData"]["exchange"]
                if exchange not in min_ts_per_exchange or item["ts"] < min_ts_per_exchange[exchange]["ts"]:
                    min_ts_per_exchange[exchange] = item
            return list(min_ts_per_exchange.values())

        return flat_results

    except Exception as e:
        logging.error(f"DB Fetch Error: {e}\n{traceback.format_exc()}")
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Internal Server Error")


def get_coinlist(exchange, coin):
    coinlist = []
    for exch in exchange:
        if exch in ["binance", "phemex", "binancespot", "arkham", "arkhamspot"]:
            coinlist.append(f"{coin}usdt")
        elif exch == "bitfinex":
            coinlist.append(f"t{coin}usd")
        elif exch == "bitmex" and coin == "btc":
            coinlist.append("xbtusd")
        else:
            coinlist.append(f"{coin}usd")
    return coinlist


async def get_data(params, background_tasks: BackgroundTasks):
    try:
        res = CatalogLoader.get_catalog(request_type=params.endpoint_name)
        if "not_found" in res:
            raise_http_exception(
                status_code=422,
                error_code="INVALID_INPUT",
                message="Invalid Endpoint Name",
            )
        collection = API_COLLECTION[params.endpoint_name] if params.endpoint_name not in {"whalePositionDominance", "traderSentimentGap"} else None
        exchange_list = list(res.keys())
        symbol = get_coinlist(exchange_list, params.coin)
        data = await get_api_data_availability(params.endpoint_name, exchange_list, symbol, collection)
        for idx, item in enumerate(data):
            meta = item.get("metaData", {})
            data[idx]["availability_from"] = item.get("ts").strftime("%Y-%m-%d %H:%M:%S") if item.get("ts") else item.get("_id").strftime("%Y-%m-%d %H:%M:%S")
            data[idx]["exchange"] = meta.get("exchange", "NA")
            data[idx]["symbol"] = meta.get("symbol", "NA")
            item.pop("ts", None)
            item.pop("metaData", None)
        return data

    except HTTPException:
        traceback.print_exc()
        raise_http_exception(
            status_code=500,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )
