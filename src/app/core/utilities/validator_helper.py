from datetime import timedelta
from typing import Any, TypeVar

from fastapi import Depends, Request
from pydantic import BaseModel

from src.app.core.constants import DATA_LIMIT, DATA_LIMIT_DAYS, MARKET_TYPE
from src.app.core.utilities.catalog_loader import CatalogLoader
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.time_helper import (
    get_utc_date,
    round_down_timestamp,
)

T = TypeVar("T", bound=BaseModel)


def validate_exchange_and_coin(
    params: BaseModel,
    exchange_coin_info: dict[str, Any],
    is_multi_exchange: bool,
) -> dict[str, Any]:
    exchange_list = params.exchange.split(",") if params.exchange else []
    if not exchange_list:
        if hasattr(params, "marketTypes"):
            market_type = MARKET_TYPE.get(params.marketTypes.value, {})
            exchange_list = [exchange.strip() for exchange in exchange_coin_info if exchange in market_type]
            if not exchange_list:
                raise_http_exception(
                    status_code=422,
                    error_code="INVALID_INPUT",
                    message=f"No exchanges are available in the '{params.markettypes.value}' market for this indicator.",
                )
        else:
            exchange_list = list(exchange_coin_info.keys())
    if not is_multi_exchange and (len(exchange_list) > 1 or len(params.coin.split(",")) > 1):
        return raise_http_exception(
            status_code=422,
            error_code="INVALID_INPUT",
            message="Multiple exchanges or coins are not allowed. Please provide only one exchange and one coin.",
        )
    for idx, exchange in enumerate(exchange_list):
        original_exchange = exchange.strip()
        normalized_exchange = original_exchange.replace("_", "").lower() if original_exchange.lower() == "okx_qtrly" else original_exchange.lower()

        # Ensure keys are also lowercase
        if normalized_exchange not in {k.lower(): v for k, v in exchange_coin_info.items()}:
            return raise_http_exception(status_code=422, error_code="INVALID_INPUT", message=f"Invalid exchange: '{original_exchange}' for this API.")

        normalized_coin = params.coin.lower()
        exchange_coin_map = {k.lower(): v for k, v in exchange_coin_info.items()}
        valid_coins = [coin.lower() for coin in exchange_coin_map[normalized_exchange]]

        if normalized_coin not in valid_coins:
            return raise_http_exception(status_code=422, error_code="INVALID_INPUT", message=f"Invalid coin: '{params.coin}' for exchange '{original_exchange}'.")

        exchange_list[idx] = normalized_exchange
    return {"exchange": exchange_list, "coin": params.coin}


def validate_wbtc_req(member: str):
    if member not in CatalogLoader.get_wbtc_members() and member != "all":
        raise_http_exception(
            status_code=422,
            error_code="INVALID_INPUT",
            message=f"Invalid wbtc member: '{member}'.",
        )


def validate_trollbox_leaderboard_req(user: str, path):
    if path == "/v2/leaderboardNotionalProfit" and user not in CatalogLoader.get_leaderboard_users() and user != "all":
        raise raise_http_exception(
            status_code=422,
            error_code="INVALID_INPUT",
            message=f"Invalid leaderboard user: '{user}'.",
        )
    if path == "/v2/trollbox" and user not in CatalogLoader.get_trollbox_users() and user != "all":
        raise raise_http_exception(
            status_code=422,
            error_code="INVALID_INPUT",
            message=f"Invalid trollbox user: '{user}'.",
        )


def validate_endpoint_req(endpoint_name: str):
    if endpoint_name not in CatalogLoader.get_endpoint_names():
        raise_http_exception(
            status_code=422,
            error_code="INVALID_INPUT",
            message=f"Invalid endpoint name: '{endpoint_name}'.",
        )


def validate_date_range(params: BaseModel, interval_name: str) -> None:
    allowed_days = DATA_LIMIT_DAYS[interval_name][params.timeframe]
    allowed_date_upto = get_utc_date() - timedelta(days=allowed_days)

    if params.startTime < allowed_date_upto.timestamp():
        params.startTime = round_down_timestamp(allowed_date_upto.timestamp(), params.timeframe)
        if params.startTime > params.endTime:
            raise_http_exception(
                status_code=422,
                error_code="INVALID_INPUT",
                message=f"'startTime' should be later than {allowed_date_upto.strftime('%Y-%m-%d %H:%M UTC')} (approximately {DATA_LIMIT[interval_name]}).",
            )


def validate_market_types(params: BaseModel, exchange_list: list[str]) -> None:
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
    if hasattr(params, "timeframe"):
        validate_date_range(params, interval_name)
    if hasattr(params, "member"):
        validate_wbtc_req(params.member)
    if hasattr(params, "user"):
        validate_trollbox_leaderboard_req(params.user, request.scope["path"])
    if hasattr(params, "endpoint_name"):
        validate_endpoint_req(params.endpoint_name)

    api_name = request.url.path.strip("/").split("/")[1]
    exchange_coin_info = CatalogLoader.get_catalog(api_name)

    # Validate exchange and coin
    validate_res = validate_exchange_and_coin(params, exchange_coin_info, is_multi_exchange)
    params.exchange = validate_res["exchange"]
    params.coin = validate_res["coin"]

    # Validate market types if applicable
    validate_market_types(params, validate_res["exchange"])

    return params


def get_validator(model: type[T], is_multi_exchange=True):
    def validator(request: Request, params: model = Depends(model)) -> model:
        params = params or Depends(model)
        return validate_request(request, params, is_multi_exchange)

    return validator
