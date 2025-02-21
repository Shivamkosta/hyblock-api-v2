from datetime import timedelta
from typing import Any, Dict, List, Type, TypeVar

from fastapi import HTTPException, Request
from fastapi.params import Depends
from pydantic import BaseModel, ValidationError

from src.app.core.constants import DATA_LIMIT, DATA_LIMIT_DAYS, MARKET_TYPE
from src.app.core.utilities.catalog_loader import CatalogLoader
from src.app.core.utilities.time_helper import get_utc_date, round_down_timestamp

T = TypeVar("T", bound=BaseModel)

def validate_exchange_and_coin(params: BaseModel, exchange_coin_info: Dict[str, Any], is_multi_exchange: bool) -> Dict[str, Any]:
    exchange_list = params.exchange.split(",") if params.exchange else []

    if not exchange_list:
        if hasattr(params, "marketTypes"):
            market_type = MARKET_TYPE.get(params.marketTypes.value, {})
            exchange_list = [exchange for exchange in exchange_coin_info.keys() if exchange in market_type]
            if not exchange_list:
                raise HTTPException(
                    status_code=422,
                    detail=f"No exchanges are available in the '{params.marketTypes.value}' market for this indicator."
                )
        else:
            exchange_list = list(exchange_coin_info.keys())

    if not is_multi_exchange and (len(exchange_list) > 1 or len(params.coin.split(",")) > 1):
        raise HTTPException(
            status_code=422,
            detail="Multiple exchanges or coins are not allowed. Please provide only one exchange and one coin."
        )

    for exchange in exchange_list:
        normalized_exchange = exchange.replace("_", "") if exchange == "okx_qtrly" else exchange
        if normalized_exchange not in exchange_coin_info:
            raise HTTPException(
                status_code=422,
                detail=f"Invalid exchange: '{exchange}' for this API."
            )
        if params.coin not in exchange_coin_info[normalized_exchange]:
            raise HTTPException(
                status_code=422,
                detail=f"Invalid coin: '{params.coin}' for exchange '{exchange}'."
            )

    return {"exchange": exchange_list, "coin": params.coin}


def validate_date_range(params: BaseModel, interval_name: str) -> None:
    allowed_days = DATA_LIMIT_DAYS[interval_name][params.timeframe]
    allowed_date_upto = get_utc_date() - timedelta(days=allowed_days)

    if params.startTime < allowed_date_upto.timestamp():
        params.startTime = round_down_timestamp(allowed_date_upto.timestamp(), params.timeframe)
        if params.startTime > params.endTime:
            raise HTTPException(
                status_code=422,
                detail=f"'startTime' should be later than {allowed_date_upto.strftime('%Y-%m-%d %H:%M UTC')} (approximately {DATA_LIMIT[interval_name]})."
            )

def validate_market_types(params: BaseModel, exchange_list: List[str]) -> None:
    if hasattr(params, "marketTypes"):
        for exchange in exchange_list:
            if exchange not in MARKET_TYPE[params.marketTypes.value]:
                raise HTTPException(
                    status_code=422,
                    detail=f"{exchange} is not a valid exchange in the {params.marketTypes.value} market."
                )
        params.marketTypes = params.marketTypes.value

def validate_request(request: Request, params: T, is_multi_exchange: bool) -> T:
    """Validate the request parameters, including exchange, coin, and date range."""
    try:
        interval_name = request.state.user["plan_details"]["interval"]
        validate_date_range(params, interval_name)

        api_name = request.url.path.strip("/").split("/")[1]
        exchange_coin_info = CatalogLoader.get_catalog(api_name)

        # Validate exchange and coin
        validate_res = validate_exchange_and_coin(params, exchange_coin_info, is_multi_exchange)
        params.exchange = validate_res["exchange"]
        params.coin = validate_res["coin"]

        # Validate market types if applicable
        validate_market_types(params, validate_res["exchange"])

        return params

    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e))


# Wrapper to enforce type for FastAPI's Depends
def get_validator(model: Type[T], is_multi_exchange=True):
    def validator(request: Request, params: model = Depends()) -> model:
        return  validate_request(request, params, is_multi_exchange)
    return validator





# def validate_exchange_and_coin(params, exchange_coin_info, is_multi_exchange=True):
#     exchange_list = params.exchange.split(',')
#     if params.exchange == "":
#         if hasattr(params, 'marketTypes'):
#             exchange_list = [
#                 exchange_ for exchange_ in exchange_coin_info.keys()
#                 if exchange_ in MARKET_TYPE.get(params.marketTypes.value, {})
#             ]
#             if not exchange_list:
#                 raise HTTPException(
#                     status_code=422,
#                     detail=f"No exchanges are available in the '{params.marketTypes.value}' market for this indicator."
#                 )
#         else:
#             exchange_list = list(exchange_coin_info.keys())
#     if not is_multi_exchange and (len(exchange_list) > 1 or len(params.coin.split(','))>1):
#         raise HTTPException(
#             status_code=422,
#             detail="Multiple exchanges are not allowed. Please provide only one exchange"
#         )
#     if len(params.coin.split(','))>1:
#         raise HTTPException(
#             status_code=422,
#             detail="Multiple coins are not allowed. Please provide only one coin"
#         )
#     for exchange in exchange_list:
#         if exchange == "okx_qtrly":
#             exchange = exchange.replace("_", "")
#         if exchange not in exchange_coin_info:
#             raise HTTPException(
#                 status_code=422,
#                 detail=f"Invalid exchange: '{exchange}' for this API"
#             )
#         if params.coin not in exchange_coin_info[exchange]:
#             raise HTTPException(
#                 status_code=422,
#                 detail=f"Invalid coin: '{params.coin}' for exchange '{exchange}'"
#             )
#     return {"exchange": exchange_list, "coin": params.coin}
#
# T = TypeVar("T", bound=BaseModel)
#
# def validate_request(request: Request, params: T, is_multi_exchange) -> T:
#     """Extract exchange info, validate exchange & coin, and return enriched request model."""
#     try:
#         interval_name = request.state.user['plan_details']['interval']
#         allowed_days = DATA_LIMIT_DAYS[interval_name][params.timeframe]
#         allowed_date_upto = get_utc_date() - timedelta(days=allowed_days)
#
#         if params.startTime < allowed_date_upto.timestamp():
#             params.startTime = round_down_timestamp(allowed_date_upto.timestamp(), params.timeframe)
#             if params.startTime > params.endTime:
#                 raise HTTPException(status_code=422, detail=f"'startTime' should be later than {allowed_date_upto.strftime("%Y-%m-%d %H:%M UTC")} (approximately {DATA_LIMIT[interval_name]}).")
#
#         api_name = request.url.path.strip("/").split("/")[1]
#         exchange_coin_info = CatalogLoader.get_catalog(api_name)
#
#         # Validate exchange and coin
#         validate_res = validate_exchange_and_coin(params, exchange_coin_info, is_multi_exchange)
#
#         # Return updated params
#         params.exchange = validate_res['exchange']
#         params.coin = validate_res['coin']
#         if hasattr(params, 'marketTypes'):
#             for exchange in validate_res['exchange']:
#                 if exchange not in MARKET_TYPE[params.marketTypes.value]:
#                     raise HTTPException(status_code=422,
#                                         detail=f"{exchange} is not valid exchange in {params.marketTypes.value} market")
#             params.marketTypes = params.marketTypes.value
#         return params
#
#     except ValidationError as e:
#         raise HTTPException(status_code=422, detail=str(e))
