from fastapi import BackgroundTasks, Request

from src.app.core.utilities.catalog_loader import CatalogLoader
from src.app.core.utilities.exception_helper import raise_http_exception


async def get_data(request: Request, params, background_tasks: BackgroundTasks):
    request_type_value = "bidAsk" if params.endpointName == "all" else params.endpointName
    exchange_wise_coin = CatalogLoader.get_catalog(request_type=request_type_value)

    # validate endpointName
    if "not_found" in exchange_wise_coin:
        raise raise_http_exception(status_code=422, error_code="INVALID_INPUT", message="Invalid Endpoint Name")
    exchange_wise_coins_list = {k: list(v) for k, v in exchange_wise_coin.items()}

    if params.exchange == "all" and params.symbol == "all" and params.endpointName == "all":
        return {"data": exchange_wise_coins_list}

    exchange_list = set(params.exchange.split(",")) if params.exchange != "all" else set(exchange_wise_coins_list.keys())
    symbol_list = set(params.symbol.split(",")) if params.symbol != "all" else None

    # Validate exchanges
    for exch in exchange_list:
        if exch.lower() not in set(exchange_wise_coins_list.keys()):
            return raise_http_exception(status_code=422, error_code="INVALID_INPUT", message=f"Invalid exchange: '{exch.lower()}' for this API.")

    # Filter the output
    filtered_result = {}
    for exch in exchange_list:
        coins = exchange_wise_coins_list.get(exch.lower(), [])
        if symbol_list is not None:
            for sym in symbol_list:
                if sym.lower() not in coins:
                    return raise_http_exception(status_code=422, error_code="INVALID_INPUT", message=f"Invalid symbol: '{sym}' for this API.")
            filtered_symbols = [sym.lower() for sym in coins if sym.lower() in symbol_list]
        else:
            filtered_symbols = coins

        if filtered_symbols:
            filtered_result[exch.lower()] = filtered_symbols

    return {"data": filtered_result}
