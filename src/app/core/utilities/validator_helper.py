from datetime import timedelta
from typing import Any, TypeVar

from fastapi import Depends, Request
from pydantic import BaseModel

from src.app.core.constants import DATA_LIMIT_DAYS, MARKET_TYPE, exchange_mapping
from src.app.core.utilities.catalog_loader import CatalogLoader
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.time_helper import (
    get_utc_date,
)

T = TypeVar("T", bound=BaseModel)


def validate_exchange_and_coin(
    params: BaseModel,
    exchange_coin_info: dict[str, Any],
    is_multi_exchange: bool,
) -> dict[str, Any]:
    combined_market_types = {**MARKET_TYPE}
    exchange_list = params.exchange.split(",") if params.exchange else []

    # If no exchange provided, fallback to marketTypes or all exchanges
    if not exchange_list:
        if hasattr(params, "marketTypes"):
            market_type = combined_market_types.get(params.marketTypes.value, {})
            exchange_list = [exchange.strip() for exchange in exchange_coin_info if exchange in market_type]
            if not exchange_list:
                raise raise_http_exception(
                    status_code=422,
                    error_code="INVALID_INPUT",
                    message=f"No exchanges are available in the '{params.marketTypes.value}' market for this indicator.",
                )
        else:
            exchange_list = list(exchange_coin_info.keys())

    # Disallow multiple exchanges/coins if flag is set
    if not is_multi_exchange and (len(exchange_list) > 1 or len(params.coin.split(",")) > 1):
        raise raise_http_exception(
            status_code=422,
            error_code="INVALID_INPUT",
            message="Multiple exchanges or coins are not allowed. Please provide only one exchange and one coin.",
        )

    valid_exchanges = []
    invalid_exchanges = []

    for exchange in exchange_list:
        exchange = exchange.strip()
        normalized_exchange = exchange.replace("_", "").lower() if exchange == "okx_qtrly" else exchange

        if normalized_exchange not in exchange_coin_info:
            invalid_exchanges.append(exchange)
            continue

        if params.coin not in exchange_coin_info[normalized_exchange]:
            continue

        valid_exchanges.append(normalized_exchange)

    # Handle invalid exchanges explicitly
    if invalid_exchanges:
        raise raise_http_exception(
            status_code=422,
            error_code="INVALID_INPUT",
            message=f"Invalid exchange: {', '.join(invalid_exchanges)}",
        )

    # Handle invalid coin after exchanges are validated
    if not valid_exchanges:
        mapped_exchanges = [exchange_mapping.get(ex, ex) for ex in exchange_list]
        raise raise_http_exception(
            status_code=422,
            error_code="INVALID_INPUT",
            message=f"Invalid coin: '{params.coin}' for exchange: {', '.join(mapped_exchanges)}",
        )

    return {"exchange": valid_exchanges, "coin": params.coin}


def validate_wbtc_req(member: str):
    if member not in CatalogLoader.get_wbtc_members() and member != "all":
        raise_http_exception(
            status_code=422,
            error_code="INVALID_INPUT",
            message=f"Invalid wbtc member: '{member}'.",
        )


def validate_trollbox_leaderboard_req(user: str, path):
    if path == "/leaderboardNotionalProfit" and user not in CatalogLoader.get_leaderboard_users() and user != "all":
        raise raise_http_exception(
            status_code=422,
            error_code="INVALID_INPUT",
            message=f"Invalid leaderboard user: '{user}'.",
        )
    if path == "/trollbox" and user not in CatalogLoader.get_trollbox_users() and user != "all":
        raise raise_http_exception(
            status_code=422,
            error_code="INVALID_INPUT",
            message=f"Invalid trollbox user: '{user}'.",
        )


def validate_endpoint_req(endpointName: str):
    if endpointName not in CatalogLoader.get_endpoint_names():
        raise raise_http_exception(
            status_code=422,
            error_code="INVALID_INPUT",
            message=f"Invalid endpoint name: '{endpointName}'.",
        )


def validate_date_range(params: BaseModel, interval_name: str) -> None:
    if hasattr(params, "lookback") and params.lookback:
        allowed_days = DATA_LIMIT_DAYS[interval_name][params.lookback.value]
        field_name = "timestamp"
        input_time = params.timestamp
    elif hasattr(params, "timeframe") and params.timeframe:
        allowed_days = DATA_LIMIT_DAYS[interval_name][params.timeframe]
        field_name = "startTime"
        input_time = params.startTime
    else:
        allowed_days = 1095 if interval_name == "yearly" else 90
        field_name = "timestamp"
        input_time = params.timestamp
    allowed_date_upto = get_utc_date() - timedelta(days=allowed_days)

    if input_time is not None and input_time < allowed_date_upto.timestamp():
        raise raise_http_exception(
            status_code=422,
            error_code="INVALID_INPUT",
            message=(f"'{field_name}' should be later than {allowed_date_upto.strftime('%Y-%m-%d %H:%M UTC')} (approximately {allowed_days} days)."),
        )


def validate_market_types(params: BaseModel, exchange_list: list[str]) -> None:
    if hasattr(params, "marketTypes"):
        for exchange in exchange_list:
            if exchange not in MARKET_TYPE.get(params.marketTypes.value, set()):
                exchange = exchange_mapping.get(exchange, exchange)
                raise raise_http_exception(
                    status_code=422,
                    error_code="INVALID_INPUT",
                    message=f"{exchange} is not a valid exchange in the {params.marketTypes.value} marketTypes.",
                )
        params.marketTypes = params.marketTypes.value


def validate_extra_fields(req_dict: dict, params_dict: dict):
    extra_keys = [key for key in req_dict if key not in params_dict]
    if extra_keys:
        raise_http_exception(
            status_code=422,
            error_code="INVALID_INPUT",
            message=f"Extra inputs {extra_keys} {'are' if len(extra_keys) > 1 else 'is'} not permitted, allowed fields are {list(params_dict.keys())}",
        )


def validate_request(request: Request, params: T, is_multi_exchange: bool) -> T:
    """Validate the request parameters, including exchange, coin, and date range."""
    validate_extra_fields(dict(request.query_params), params.model_dump())
    interval_name = request.state.user["plan_details"]["interval"]
    if hasattr(params, "timeframe"):
        validate_date_range(params, interval_name)
    if hasattr(params, "startTime"):
        validate_date_range(params, interval_name)
    if hasattr(params, "timestamp"):
        validate_date_range(params, interval_name)
    if hasattr(params, "member"):
        validate_wbtc_req(params.member)
    if hasattr(params, "user"):
        validate_trollbox_leaderboard_req(params.user, request.scope["path"])
    if hasattr(params, "endpointName"):
        validate_endpoint_req(params.endpointName)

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
