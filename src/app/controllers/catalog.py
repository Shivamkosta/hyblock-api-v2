from fastapi import BackgroundTasks, Request

from src.app.core.utilities.catalog_loader import CatalogLoader
from src.app.core.utilities.exception_helper import raise_http_exception


async def get_data(request: Request, params, background_tasks: BackgroundTasks):
    endpoint_names = CatalogLoader.get_endpoint_names()
    request_type_value = "bidAsk" if params.endpointName == "all" else params.endpointName

    # validate endpointName
    if request_type_value not in endpoint_names:
        return raise_http_exception(status_code=422, error_code="INVALID_INPUT", message=f"Invalid endpoint_name: '{request_type_value}'.")
    exchange_wise_coin = CatalogLoader.get_catalog(request_type=request_type_value)
    exchange_wise_coins_list = {k: list(v) for k, v in exchange_wise_coin.items()}

    if params.exchange == "all" and params.symbol == "all" and params.endpointName == "all":
        return {"data": exchange_wise_coins_list}

    exchange_list = set(params.exchange.split(",")) if params.exchange != "all" else set(exchange_wise_coins_list.keys())
    symbol_list = set(params.symbol.split(",")) if params.symbol != "all" else None

    # Validate exchanges
    invalid_exchanges = exchange_list - set(exchange_wise_coins_list.keys())
    if invalid_exchanges:
        return raise_http_exception(status_code=422, error_code="INVALID_INPUT", message=f"Invalid exchange: '{invalid_exchanges}' for this API.")

    # Filter the output
    filtered_result = {}
    for exch in exchange_list:
        coins = exchange_wise_coins_list.get(exch, [])
        if symbol_list is not None:
            for sym in symbol_list:
                if sym not in coins:
                    return raise_http_exception(status_code=422, error_code="INVALID_INPUT", message=f"Invalid symbol: '{sym}' for this API.")
            filtered_symbols = [sym for sym in coins if sym in symbol_list]
        else:
            filtered_symbols = coins

        if filtered_symbols:
            filtered_result[exch] = filtered_symbols

    return {"data": filtered_result}
