import asyncio
import logging
import traceback

from fastapi import BackgroundTasks, HTTPException

from src.app.core.constants import API_COLLECTION
from src.app.core.database import get_collection_instance
from src.app.core.enums import Dbs
from src.app.core.utilities.catalog_loader import CatalogLoader
from src.app.core.utilities.exception_helper import raise_http_exception


async def get_api_data_availability(exchanges, symbols, collection):
    try:
        db_collection = await get_collection_instance(Dbs.ANALYTICS_DATA, collection)
        availability_tasks = []

        for exchange, symbol in zip(exchanges, symbols):
            availability_tasks.append(
                db_collection.find({"metaData.symbol": symbol, "metaData.exchange": exchange}, {"ts": 1, "metaData.symbol": 1, "metaData.exchange": 1, "_id": 0})
                .sort("ts", 1)
                .limit(1)
                .to_list(length=1)
            )

        db_datas = await asyncio.gather(*availability_tasks)

        # Flatten the result, because each `.to_list(length=1)` returns a list
        availability = [item[0] for item in db_datas if item]
        return availability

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
        collection = API_COLLECTION[params.endpoint_name]
        res = CatalogLoader.get_catalog(request_type=params.endpoint_name)
        exchange_list = list(res.keys())
        symbol = get_coinlist(exchange_list, params.coin)
        data = await get_api_data_availability(exchange_list, symbol, collection)
        for idx, item in enumerate(data):
            data[idx]["availability_from"] = item["ts"].strftime("%Y-%m-%d %H:%M:%S")
            data[idx]["exchange"] = item["metaData"]["exchange"]
            data[idx]["symbol"] = item["metaData"]["symbol"]
            del item["ts"], item["metaData"]
        return data

    except HTTPException:
        raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )
