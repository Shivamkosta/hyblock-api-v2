from typing import List, Optional, Tuple, Type, TypeVar

from fastapi import Request, HTTPException
from fastapi.params import Depends
from pydantic import ValidationError, BaseModel

from src.app.core.constants import COLLECTION, INTERVALS
from src.app.core.utilities.catalog_loader import CatalogLoader
from src.app.core.utilities.time_helper import get_time_list
from src.app.schemas.common.base_request import BaseRequestModel


def find_first_missing_date(redisdata, timelist: List[int]) -> Tuple[Optional[int], int]:
    redis_index = 0
    for ts_index, ts in enumerate(timelist):
        if redis_index >= len(redisdata) or ts != redisdata[redis_index]['_id'].timestamp():
            return ts, ts_index
        if ts == redisdata[redis_index]['_id'].timestamp():
            redis_index += 1
    return None, -1

def merge_db_redis_data(redis_data, db_data):
    db_index = 0
    redis_index = 0
    resultant = []

    while redis_index < len(redis_data) or db_index < len(db_data):
        # If db_data is exhausted, take from redis_data
        if db_index >= len(db_data):
            resultant.append(redis_data[redis_index])
            redis_index += 1
        # If redis_data is exhausted, take from db_data
        elif redis_index >= len(redis_data):
            resultant.append(db_data[db_index])
            db_index += 1
        # Compare timestamps and merge correctly
        elif redis_data[redis_index]['_id'].timestamp() == db_data[db_index]['_id'].timestamp():
            resultant.append(db_data[db_index])  # Prefer DB data over Redis
            redis_index += 1
            db_index += 1
        elif redis_data[redis_index]['_id'].timestamp() < db_data[db_index]['_id'].timestamp():
            resultant.append(redis_data[redis_index])
            redis_index += 1
        else:
            resultant.append(db_data[db_index])
            db_index += 1

    return resultant

def normalize_response(response):
    for data in response:
        data['openDate'] = int(data['_id'].timestamp())
        del data['_id']
    return response

def construct_args(params, field_mapper, indicator, outer_keys=None):
    outer_keys = outer_keys or ['d']
    return {
        "exchanges": params.exchange,
        "exchange": params.exchange[0],
        "symbol": params.coin,
        "timeframe": params.timeframe,
        "limit": params.limit,
        "startTime": params.startTime,
        "endTime": params.endTime,
        "indicator": indicator,
        "interval": INTERVALS[params.timeframe],
        "is_snapshot": False,
        "collection_interval_in_min": 1,
        "collection_name": COLLECTION[indicator],
        "field_mapper": field_mapper,
        'outer_keys': outer_keys,
        "timelist": get_time_list({"startTime": params.startTime, "endTime": params.endTime, "interval": INTERVALS[params.timeframe]}),
    }


def aggregate_exchange_nested_data(exchanges_data, outer_keys, args):
    """
    Aggregates nested exchange data based on timestamps and specified fields.

    Args:
        exchanges_data (list): List of exchange data, where each exchange is a list of timestamped entries.
        outer_keys (list): List of outer keys to aggregate (e.g., ['all', '0To100', ...]).
        args (dict): Configuration arguments including:
            - startTime (int): Start timestamp.
            - endTime (int): End timestamp.
            - interval (int): Time interval between data points.
            - aggregation_fields (list): List of inner fields to aggregate (e.g., ['buyVolume', 'sellVolume']).

    Returns:
        list: Aggregated data with timestamps and summed fields.
    """
    start_time, end_time, interval = args['startTime'], args['endTime'], args['interval']
    inner_fields = args.get('aggregation_fields', [])
    result = []
    pointers = [0] * len(exchanges_data)  # Track current position for each exchange

    while start_time <= end_time:
        # Initialize result data for the current timestamp
        result_data = {'openDate': start_time, **{field: 0 for field in inner_fields}}

        for exchange_idx, exchange_data in enumerate(exchanges_data):
            ptr = pointers[exchange_idx]

            # Skip if pointer is out of bounds
            if ptr >= len(exchange_data):
                continue

            entry = exchange_data[ptr]

            # Process entry if timestamp matches
            if entry['openDate'] == start_time:
                for outer_key in outer_keys:
                    outer_data = entry.get(outer_key, {})
                    for inner_key in inner_fields:
                        result_data[inner_key] += outer_data.get(inner_key, 0)

                # Move pointer forward
                pointers[exchange_idx] += 1

        result.append(result_data)
        start_time += interval
    return result


def validate_exchange_and_coin(params, exchange_coin_info, is_multi_exchange=True):
    exchange_list = params.exchange.split(',')
    if not is_multi_exchange and (len(exchange_list) > 1 or len(params.coin.split(','))>1):
        raise HTTPException(
            status_code=422,
            detail="Multiple exchanges are not allowed. Please provide only one exchange"
        )
    if len(params.coin.split(','))>1:
        raise HTTPException(
            status_code=422,
            detail="Multiple coins are not allowed. Please provide only one coin"
        )
    for exchange in exchange_list:
        if exchange not in exchange_coin_info:
            raise HTTPException(
                status_code=422,
                detail=f"Invalid exchange: {exchange}"
            )
        if params.coin not in exchange_coin_info[exchange]:
            raise HTTPException(
                status_code=422,
                detail=f"Invalid coin: {params.coin} for exchange {exchange}"
            )
    return {"exchange": exchange_list, "coin": params.coin}

T = TypeVar("T", bound=BaseModel)

def validate_request(request: Request, params: T, is_multi_exchange) -> T:
    """Extract exchange info, validate exchange & coin, and return enriched request model."""
    try:
        # Extract exchange-specific data
        api_name = request.url.path.strip("/").split("/")[1]
        exchange_coin_info = CatalogLoader.get_catalog(api_name)

        # Validate exchange and coin
        validate_res = validate_exchange_and_coin(params, exchange_coin_info, is_multi_exchange)

        # Return updated params
        params.exchange = validate_res['exchange']
        params.coin = validate_res['coin']
        return params

    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e))

# Wrapper to enforce type for FastAPI's Depends
def get_validator(model: Type[T], is_multi_exchange=True):
    def validator(request: Request, params: model = Depends()) -> model:
        return  validate_request(request, params, is_multi_exchange)
    return validator

def get_symbol(exchange, coin):
    if exchange in ["binance", "phemex", "binancespot"]:
        return f"{coin}usdt"
    elif exchange in ["bitfinex"]:
        return f"t{coin}usd"
    elif exchange in ["bitmex"] and coin == "btc":
        return f"xbtusd"
    else:
        return f"{coin}usd"