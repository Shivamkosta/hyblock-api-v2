from fastapi import BackgroundTasks, Request

from src.app.core.constants import exchange_mapping
from src.app.core.utilities.catalog_loader import CatalogLoader
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.logger import logger

endpoints = {
    "userBotRatio",
    "fearAndGreed",
    "trollbox",
    "stablecoinPremiumP2P",
    "wbtcMintBurn",
    "leaderboardNotionalProfit",
    "leaderboardROEProfit",
}
invalid_endpoint_name = {
    "binanceGlobalAccounts",
    "anchoredBinanceGlobalAccounts",
    "binanceTopTraderAccounts",
    "binanceTopTraderPositions",
    "anchoredBinanceTopTraderAccounts",
    "anchoredBinanceTopTraderPositions",
    "binanceTrueRetailLongShort",
    "binanceWhaleRetailDelta",
    "anchoredBinanceWhaleRetailDelta",
    "bitmexLeaderboardNotionalProfit",
    "bitmexLeaderboardROEProfit",
    "okxGlobalAccounts",
    "okxTopTraderAccounts",
    "okxWhaleRetailDelta",
    "huobiTopTraderAccounts",
    "huobiTopTraderPositions",
    "bybitGlobalAccounts",
    "volumeProfile",
    "openInterestProfile",
}
global_endpoint_name = {"globalBidAsk", "globalBidAskRatio", "globalBidAskDelta", "globalBidAskRatioIncreaseDecrease", "globalCombinedBook", "globalAsksIncreaseDecrease", "globalBidsIncreaseDecrease"}
allowed = {"btc", "eth"}


async def get_data(request: Request, background_tasks: BackgroundTasks, params):
    modified_exchanges = {}
    request_type_value = "allExchanges" if params.endpointName == "all" else params.endpointName
    exchange_wise_coin = CatalogLoader.get_catalog(request_type=request_type_value)
    exchange_list = list(exchange_wise_coin.keys())
    list_of_exchange = [exchange_mapping.get(exch, exch) for exch in exchange_list]

    if params.endpointName in endpoints:
        return {"data": {"message": ["Exchange and Coin fields are not available."]}}
    if params.endpointName in invalid_endpoint_name:
        return {"data": {"message": ["Invalid endpoint name."]}}
    if params.exchange in exchange_mapping:
        return {"data": {"message": [f"Invalid exchange {params.exchange}"]}}
    if params.endpointName in global_endpoint_name:
        return {"data": {"message": [f"supported exchange: {list_of_exchange} this is a global indicator, coin list not required."]}}

    # validate endpointName
    if "not_found" in exchange_wise_coin:
        raise raise_http_exception(status_code=422, error_code="INVALID_INPUT", message="Invalid Endpoint Name")
    exchange_wise_coins_list = {k: list(v) for k, v in exchange_wise_coin.items()}
    for key, value in exchange_wise_coins_list.items():
        mapped_key = exchange_mapping.get(key, key)
        modified_exchanges[mapped_key] = value
    if params.exchange == "all" and params.symbol == "all" and params.endpointName == "all":
        background_tasks.add_task(logger, request, params, 200, "Request successful")
        return {"data": modified_exchanges}

    exchange_list = set(params.exchange.split(",")) if params.exchange != "all" else set(modified_exchanges.keys())
    symbol_list = set(params.symbol.split(",")) if params.symbol != "all" else None

    # Validate exchanges
    for exch in exchange_list:
        if exch.lower() not in set(modified_exchanges.keys()):
            return raise_http_exception(status_code=422, error_code="INVALID_INPUT", message=f"Invalid exchange: '{exch.lower()}' for this API.")

    # Filter the output
    filtered_result = {}
    for exch in exchange_list:
        coins = set(modified_exchanges.get(exch.lower(), []))

        if symbol_list is not None:
            filtered_symbols = [sym for sym in symbol_list if sym in coins]
            if not filtered_symbols:
                continue  # No matching symbols in this exchange, skip it
        else:
            filtered_symbols = list(coins)

        if filtered_symbols:
            exchange = exch.lower()
            exchange = exchange_mapping.get(exchange, exchange)
            filtered_result[exchange] = filtered_symbols

    if params.endpointName == "bvol":
        filtered_result[exchange_mapping["binance"]] = [coin for coin in filtered_result[exchange_mapping["binance"]] if coin in allowed]
    if params.endpointName == "dvol":
        filtered_result[exchange_mapping["deribit"]] = [coin for coin in filtered_result[exchange_mapping["deribit"]] if coin in allowed]
    background_tasks.add_task(logger, request, params, 200, "Request successful")
    return {"data": filtered_result}
