from datetime import timedelta
from typing import Any, Dict, List, Type, TypeVar

from fastapi import Request
from fastapi.params import Depends
from pydantic import BaseModel

from src.app.core.constants import DATA_LIMIT, DATA_LIMIT_DAYS, MARKET_TYPE
from src.app.core.utilities.catalog_loader import CatalogLoader
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.time_helper import get_utc_date, round_down_timestamp

T = TypeVar("T", bound=BaseModel)


def validate_exchange_and_coin(
    params: BaseModel, exchange_coin_info: Dict[str, Any], is_multi_exchange: bool
) -> Dict[str, Any]:
    exchange_list = params.exchange.split(",") if params.exchange else []

    if not exchange_list:
        if hasattr(params, "marketTypes"):
            market_type = MARKET_TYPE.get(params.marketTypes.value, {})
            exchange_list = [
                exchange
                for exchange in exchange_coin_info.keys()
                if exchange in market_type
            ]
            if not exchange_list:
                raise_http_exception(
                    status_code=422,
                    error_code="INVALID_INPUT",
                    message=f"No exchanges are available in the '{params.marketTypes.value}' market for this indicator.",
                )
        else:
            exchange_list = list(exchange_coin_info.keys())

    if not is_multi_exchange and (
        len(exchange_list) > 1 or len(params.coin.split(",")) > 1
    ):
        raise_http_exception(
            status_code=422,
            error_code="INVALID_INPUT",
            message="Multiple exchanges or coins are not allowed. Please provide only one exchange and one coin.",
        )

    for exchange in exchange_list:
        normalized_exchange = (
            exchange.replace("_", "") if exchange == "okx_qtrly" else exchange
        )
        if normalized_exchange not in exchange_coin_info:
            raise_http_exception(
                status_code=422,
                error_code="INVALID_INPUT",
                message=f"Invalid exchange: '{exchange}' for this API.",
            )

        if params.coin not in exchange_coin_info[normalized_exchange]:
            raise_http_exception(
                status_code=422,
                error_code="INVALID_INPUT",
                message=f"Invalid coin: '{params.coin}' for exchange '{exchange}'.",
            )

    return {"exchange": exchange_list, "coin": params.coin}


def validate_date_range(params: BaseModel, interval_name: str) -> None:
    allowed_days = DATA_LIMIT_DAYS[interval_name][params.timeframe]
    allowed_date_upto = get_utc_date() - timedelta(days=allowed_days)

    if params.startTime < allowed_date_upto.timestamp():
        params.startTime = round_down_timestamp(
            allowed_date_upto.timestamp(), params.timeframe
        )
        if params.startTime > params.endTime:
            raise_http_exception(
                status_code=422,
                error_code="INVALID_INPUT",
                message=f"'startTime' should be later than {allowed_date_upto.strftime('%Y-%m-%d %H:%M UTC')} (approximately {DATA_LIMIT[interval_name]}).",
            )


def validate_market_types(params: BaseModel, exchange_list: List[str]) -> None:
    if hasattr(params, "marketTypes"):
        for exchange in exchange_list:
            if exchange not in MARKET_TYPE[params.marketTypes.value]:
                raise_http_exception(
                    status_code=422,
                    error_code="INVALID_INPUT",
                    message=f"{exchange} is not a valid exchange in the {params.marketTypes.value} market.",
                )
        params.marketTypes = params.marketTypes.value


def validate_request(request: Request, params: T, is_multi_exchange: bool) -> T:
    """Validate the request parameters, including exchange, coin, and date range."""
    interval_name = request.state.user["plan_details"]["interval"]
    validate_date_range(params, interval_name)

    api_name = request.url.path.strip("/").split("/")[1]
    exchange_coin_info = CatalogLoader.get_catalog(api_name)

    # Validate exchange and coin
    validate_res = validate_exchange_and_coin(
        params, exchange_coin_info, is_multi_exchange
    )
    params.exchange = validate_res["exchange"]
    params.coin = validate_res["coin"]

    # Validate market types if applicable
    validate_market_types(params, validate_res["exchange"])

    return params


# Wrapper to enforce type for FastAPI's Depends
def get_validator(model: Type[T], is_multi_exchange=True):
    def validator(request: Request, params: model = Depends()) -> model:
        return validate_request(request, params, is_multi_exchange)

    return validator
