from src.app.core.utilities.catalog_loader import CatalogLoader
from src.app.core.utilities.exception_helper import raise_http_exception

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
}
allowed = {"btc", "eth"}


async def get_data(params):
    request_type_value = "allExchanges" if params.endpointName == "all" else params.endpointName
    exchange_wise_coin = CatalogLoader.get_catalog(request_type=request_type_value)
    # if params.endpointName == "bvol":
    #     return {"data": {"binance": ["btc", "eth"]}}
    if params.endpointName in endpoints:
        return {"data": {"message": ["Exchange and Coin fields are not available."]}}
    if params.endpointName in invalid_endpoint_name:
        return {"data": {"message": ["Invalid endpoint name."]}}
    if params.exchange in {"binance", "bybit"}:
        return {"data": {"message": ["Invalid Exchange."]}}

    # validate endpointName
    if "not_found" in exchange_wise_coin:
        raise raise_http_exception(status_code=422, error_code="INVALID_INPUT", message="Invalid Endpoint Name")
    exchange_wise_coins_list = {k: list(v) for k, v in exchange_wise_coin.items()}
    modified_exchanges = {}
    for key, value in exchange_wise_coins_list.items():
        if key == "binance":
            modified_exchanges["binancestable"] = value
        elif key == "bybit":
            modified_exchanges["bybitcoinmargin"] = value
        else:
            modified_exchanges[key] = value

    if params.exchange == "all" and params.symbol == "all" and params.endpointName == "all":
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
        coins = modified_exchanges.get(exch.lower(), [])
        if symbol_list is not None:
            for sym in symbol_list:
                if sym.lower() not in coins:
                    return raise_http_exception(status_code=422, error_code="INVALID_INPUT", message=f"Invalid symbol: '{sym}' for this API.")
            filtered_symbols = [sym.lower() for sym in coins if sym.lower() in symbol_list]
        else:
            filtered_symbols = coins

        if filtered_symbols:
            exchange = exch.lower()
            if exchange == "binance":
                exchange = "binancestable"
            if exchange == "bybit":
                exchange = "bybitcoinmargin"
            filtered_result[exchange] = filtered_symbols
    if params.endpointName == "bvol":
        filtered_result["binancestable"] = [coin for coin in filtered_result["binancestable"] if coin in allowed]
    return {"data": filtered_result}
