import asyncio
import calendar
import copy
import json
import math
from datetime import date, datetime, timedelta

from motor.motor_asyncio import AsyncIOMotorClient

from src.app.core.constants import INTERVAL
from src.app.core.database import get_collection_instance
from src.app.core.redis import connect_redis

cached_coin_list = None
DAILY_LOOKBACK = 1
WEEKLY_LOOKBACK = 7
MONTHLY_LOOKBACK = 30
QUARTERLY_LOOKBACK = 90


async def fetch_apis_coinlist(db: AsyncIOMotorClient, database, collection, product_id):
    global cached_coin_list
    if cached_coin_list is None:
        cached_coin_list = {}
    redis = await connect_redis()
    coinlist = None  # Define coinlist outside of the loop

    if cached_coin_list.get(f"{product_id}:{collection}") is not None:
        return copy.deepcopy(cached_coin_list.get(f"{product_id}:{collection}"))

    redis_key = f"{database}:{collection}:{product_id}"
    redis_data = await redis.get(redis_key)

    if redis_data:
        coinlist = json.loads(redis_data)
        cached_coin_list[f"{product_id}:{collection}"] = coinlist
    collection_instance = db[database][collection]
    # collection_instance = await get_collection_instance(database, collection)
    cursor = collection_instance.find({"_id": product_id})

    while await cursor.fetch_next:
        coinlist = cursor.next_object()
        cached_coin_list[f"{product_id}:{collection}"] = coinlist

    if coinlist is not None:
        await redis.set(redis_key, json.dumps(coinlist))
    return copy.deepcopy(coinlist)


async def fetch_list(db: AsyncIOMotorClient, path):
    if path == "/v2/openInterestProfile" or path == "/v2/volumeProfile":
        tasks = [fetch_apis_coinlist(db, "SETTINGS", "professional_apis", path.split("/v2/")), fetch_apis_coinlist(db, "SETTINGS", "products_coin_list", "oiprofile")]

    results = await asyncio.gather(*tasks)
    return results


def lookback_mapping(lookback):
    mapping = {"d": 1, "w": 7, "mo": 30, "qtr": 90}
    return mapping.get(lookback)


def get_tf_from_lookback(lookback):
    if lookback in [DAILY_LOOKBACK, WEEKLY_LOOKBACK, MONTHLY_LOOKBACK]:
        return "5m"
    if lookback == QUARTERLY_LOOKBACK:
        return "15m"


def start_of_day(date=None):
    if date is None:
        date = datetime.now()
    today_start = datetime.combine(date, datetime.min.time())
    return today_start


def end_of_day(date=None):
    if date is None:
        date = datetime.now()
    end_day = datetime.combine(date, datetime.max.time())
    return end_day.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def start_of_week(date=None):
    if date is None:
        date = datetime.now()
    if isinstance(date, str):
        date = datetime.strptime(date, "%Y-%m-%dT%H:%M:%S.000Z")
    start_of_weeks = date - timedelta(days=date.weekday())
    start_of_week = start_of_weeks.replace(hour=0, minute=0, second=0, microsecond=0)
    return start_of_week


def end_of_week(date=None):
    if date is None:
        date = datetime.now()
    if isinstance(date, str):
        date = datetime.strptime(date, "%Y-%m-%dT%H:%M:%S.000Z")
    start_of_week_date = start_of_week(date)
    end_of_week_date = start_of_week_date + timedelta(days=6)
    end_of_week_date_time = datetime.combine(end_of_week_date, datetime.max.time())
    end_of_week_str = end_of_week_date_time.strftime("%Y-%m-%dT%H:%M:%S.000Z")
    return end_of_week_str


def start_of_month(date):
    start = datetime(date.year, date.month, 1)
    return start


def end_of_month(input_date=None):
    if input_date is None:
        input_date = datetime.now().date()
    elif isinstance(input_date, str):
        input_date = datetime.strptime(input_date, "%Y-%m-%dT%H:%M:%S.000Z").date()
    elif isinstance(input_date, datetime):
        input_date = input_date.date()
    last_day = calendar.monthrange(input_date.year, input_date.month)[1]
    end_of_month_date = date(input_date.year, input_date.month, last_day)
    end_of_month_formatted = end_of_month_date.strftime("%Y-%m-%dT%H:%M:%S.000Z")
    return end_of_month_formatted


def start_of_quarter(input_date=None):
    if input_date is None:
        input_date = date.today()
    current_month = input_date.month
    current_quarter = (current_month - 1) // 3 + 1
    start_month = 3 * (current_quarter - 1) + 1
    start_of_quarter_date = date(input_date.year, start_month, 1)
    start_of_quarter_datetime = datetime.combine(start_of_quarter_date, datetime.min.time())
    return start_of_quarter_datetime


def end_of_quarter(input_date=None):
    if input_date is None:
        input_date = datetime.now().date()
    elif isinstance(input_date, str):
        input_date = datetime.strptime(input_date, "%Y-%m-%dT%H:%M:%S.000Z").date()
    elif isinstance(input_date, datetime):
        input_date = input_date.date()
    current_month = input_date.month
    current_quarter = (current_month - 1) // 3 + 1
    end_month = 3 * current_quarter
    last_day_of_end_month = calendar.monthrange(input_date.year, end_month)[1]
    end_of_quarter_date = date(input_date.year, end_month, last_day_of_end_month)
    end_of_quarter_formatted = end_of_quarter_date.strftime("%Y-%m-%dT%H:%M:%S.000Z")
    return end_of_quarter_formatted


def get_intervals(lookback):
    tf_in_ms = INTERVAL[get_tf_from_lookback(lookback)]
    current_date = datetime.now()
    start_of_current_day = start_of_day(current_date)
    res = {"end_date": current_date.strftime("%Y-%m-%dT%H:%M:%S.000Z")}
    end_date_modified = datetime.fromtimestamp(current_date.timestamp() - (current_date.timestamp() * 1000 % tf_in_ms) / 1000)
    res.update({"end_date": end_date_modified})

    if lookback == DAILY_LOOKBACK:
        return {
            **res,
            "start_date": start_of_current_day,
            "expiration_date": end_of_day(current_date),
        }
    elif lookback == WEEKLY_LOOKBACK:
        return {
            **res,
            "start_date": start_of_week(current_date),
            "expiration_date": end_of_week(current_date),
        }
    elif lookback == MONTHLY_LOOKBACK:
        return {
            **res,
            "start_date": start_of_month(current_date),
            "expiration_date": end_of_month(current_date),
        }
    elif lookback == QUARTERLY_LOOKBACK:
        return {
            **res,
            "start_date": start_of_quarter(current_date),
            "expiration_date": end_of_quarter(current_date),
        }
    else:
        return {
            **res,
            "start_date": current_date,
            "expiration_date": current_date,
        }


async def cached_cofficient(db: AsyncIOMotorClient, profile_db, coll, cached_key):
    collection = db[profile_db][coll]
    document = await collection.find_one({"_id": cached_key})
    return document


def get_db_names(exchange):
    exchange_upper = exchange.upper()
    if exchange_upper == "BINANCE":
        return {"tradeDbName": "BINANCE_TRADE", "oiDbName": "GLOBAL_OPEN_INTEREST"}
    elif exchange_upper in ["BITMEX", "BYBIT"]:
        return {"tradeDbName": exchange_upper, "oiDbName": "GLOBAL_OPEN_INTEREST"}
    else:
        raise ValueError("Invalid Exchange")


async def get_db_query(db: AsyncIOMotorClient, exchange, start_date, end_date, ticker, lookback):
    global trade_data, oi_data
    db_names = get_db_names(exchange)
    trade_db_name = db_names["tradeDbName"]
    oi_db_name = db_names["oiDbName"]
    tf_in_ms = INTERVAL[get_tf_from_lookback(lookback)]
    pipeline_trade = [
        {"$match": {"_id": {"$gte": start_date, "$lt": end_date}}},
        {
            "$group": {
                "_id": {"$toDate": {"$subtract": [{"$toLong": "$_id"}, {"$mod": [{"$toLong": "$_id"}, tf_in_ms]}]}},
                "close": {"$last": "$close"},
                "volume": {"$sum": "$quoteAssetVol" if exchange.upper() == "BINANCE" else "$volume"},
                "buyVolume": {"$sum": "$buyQuoteAssetVolume" if exchange.upper() == "BINANCE" else "$buyVolume"},
            }
        },
        {"$sort": {"_id": 1}},
        {"$project": {"close": 1, "volume": 1, "buyVolume": 1}},
    ]
    pipeline_oi = [
        {"$match": {"_id": {"$gte": start_date, "$lt": end_date}}},
        {
            "$group": {
                "_id": {"$toDate": {"$subtract": [{"$toLong": "$_id"}, {"$mod": [{"$toLong": "$_id"}, tf_in_ms]}]}},
                "open": {"$first": "$open"},
                "high": {"$max": "$high"},
                "low": {"$min": "$low"},
                "close": {"$last": "$close"},
            }
        },
        {"$sort": {"_id": 1}},
        {"$project": {"close": 1, "open": 1, "high": 1, "low": 1, "_id": 1}},
    ]
    if exchange.upper() == "BINANCE":
        trade_collection = db[trade_db_name][f"binance_1m_{ticker}".lower()]
        trade_data = trade_collection.aggregate(pipeline_trade)
        collection = await get_collection_instance(oi_db_name, f"binance_1m_{ticker}".lower())
        oi_data = collection.aggregate(pipeline_oi)

    if exchange.upper() in ["BITMEX", "BYBIT"]:
        trade_collection = db[trade_db_name][f"{exchange}_1m_{ticker}".lower()]
        # trade_collection = await get_collection_instance(trade_db_name, f"{exchange}_1m_{ticker}".lower())
        trade_data = trade_collection.aggregate(pipeline_trade)
        collection = await get_collection_instance(oi_db_name, f"{exchange}_1m_{ticker}".lower())
        oi_data = collection.aggregate(pipeline_oi)

    all_data = await asyncio.gather(trade_data.to_list(length=None), oi_data.to_list(length=None))
    return all_data


def fill_OI_gaps(data):
    oi_map = {}
    for i, e in enumerate(data):
        if i != 0 and e["open"] == 0:
            e["open"] = data[i - 1]["close"]
        elif i == 0 and e["open"] == 0:
            e["open"] = e["close"]

        e["oiDelta"] = e["close"] - e["open"]
        oi_map[str(e["_id"].timestamp())] = e.copy()

    return oi_map


def combine_trade_and_OI(trade_data, oi_data):
    temp = {}
    for trade_date in trade_data:
        if trade_date in oi_data:
            temp[trade_date] = {
                **trade_data[trade_date],
                "oiDelta": oi_data[trade_date]["oiDelta"],
            }
        else:
            temp[trade_date] = {
                **trade_data[trade_date],
            }
    return temp


def get_profiletype(req_params, data, precise, y, currentPrice, lastUpdated, startDate):
    Profile = {}

    if "precision" in req_params or precise is None:
        precise = None if precise is None else float(precise)

        for i, e in enumerate(y):
            e = float(e.replace("-", "."))
            pr = e if precise is None or req_params["precision"] == "0" else math.floor(e / precise) * precise

            if pr in Profile:
                if Profile[pr] is not None and data[i] is not None:
                    Profile[pr] += data[i]
            else:
                Profile[pr] = data[i]

        # Optimize using list comprehension and extend()
        resultData = [{"price": e, "size": Profile[e]} for e in Profile if Profile[e] is not None]

        return {"startDate": int(startDate.timestamp()), "endDate": int(lastUpdated.timestamp()), "currentPrice": currentPrice, "data": resultData}


def addData(combined_data, cached_data):
    oiDelta = {}
    volume_total = {}
    buy_volume = {}
    volume = {}
    if cached_data and "oiDelta" in cached_data:
        oiDelta = cached_data["oiDelta"]
        volume = cached_data["volume"]
        buy_volume = cached_data["buyVolume"]
        volume_total = cached_data["volume"]
    for e in combined_data:
        close_val = str(e["close"])
        if close_val in oiDelta:
            oiDelta[close_val] = oiDelta[close_val] + (0 if e.get("oiDelta") == None else e["oiDelta"])
        else:
            oiDelta[close_val] = 0 if e.get("oiDelta") == None else e["oiDelta"]

        if close_val in volume:
            volume[close_val] = volume[close_val]
        else:
            volume[close_val] = e["volume"]
            buy_volume[close_val] = e["buyVolume"]

        if close_val in volume_total:
            volume_total[close_val] = volume_total[close_val] + e["volume"]
        else:
            volume_total[close_val] = e["volume"]

    return {"oiDelta": oiDelta, "volume_total": volume_total, "volume": volume, "buyVolume": buy_volume}


def final_output(req_params, resource, returnObj, precise, currentPrice, lastUpdated, startDate):
    global getprofiletype
    x_oi_delta = []
    x_oi_delta_open = []
    x_volume_total = []
    x_volume_delta = []
    x_sell_volume = []
    buy_volume = []
    volume = []
    y = []
    price = returnObj["volume"].keys()
    for i, e in enumerate(price):
        # calculate oidelta
        if req_params["profileType"] == "oidelta":
            x_oi_delta.append(returnObj["oiDelta"][e])

        # calculate openpositions
        if req_params["profileType"] == "openpositions":
            x_oi_delta.append(returnObj["oiDelta"][e])
            if x_oi_delta[i] is not None and x_oi_delta[i] > 0:
                x_oi_delta_open.append(x_oi_delta[i])
            else:
                x_oi_delta_open.append(0)

        # calculate volume
        if req_params["profileType"] == "volume":
            if returnObj["volume"][e]:
                x_volume_total.append(returnObj["volume"][e])
            else:
                x_volume_total.append(0)

        # calculate volumedelta
        if req_params["profileType"] == "volumedelta":
            buy_volume.append(returnObj["buyVolume"][e])
            volume.append(returnObj["volume"][e])
            x_sell_volume.append(-(returnObj["volume"][e] - returnObj["buyVolume"][e]))
            x_volume_delta.append(buy_volume[i] - -x_sell_volume[i])

        y.append(e)

    if resource == "/v2/openInterestProfile":
        if req_params["profileType"] == "oidelta":
            getprofiletype = get_profiletype(req_params, x_oi_delta, precise, y, currentPrice, lastUpdated, startDate)
        if req_params["profileType"] == "openpositions":
            getprofiletype = get_profiletype(req_params, x_oi_delta_open, precise, y, currentPrice, lastUpdated, startDate)

    if resource == "/v2/volumeProfile":
        if req_params["profileType"] == "volume":
            getprofiletype = get_profiletype(req_params, x_volume_total, precise, y, currentPrice, lastUpdated, startDate)
        if req_params["profileType"] == "volumedelta":
            getprofiletype = get_profiletype(req_params, x_volume_delta, precise, y, currentPrice, lastUpdated, startDate)

    return getprofiletype
