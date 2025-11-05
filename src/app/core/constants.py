ALLOWED_EXCHANGES = ["binance", "coinbase", "kraken"]
ALLOWED_COINS = ["BTC", "ETH", "XRP", "LTC"]
ALLOWED_TIMEFRAMES = ["1m", "5m", "15m", "1h", "4h", "1d", "1w", "1mt"]
ALLOWED_LIMITS = [5, 10, 20, 50, 100, 200, 500, 1000]
ANCHORED_SECONDS = {"1h": 3600, "4h": 4 * 3600, "1d": 24 * 3600}
BUCKET = {"all": "all", "1": "0To100", "2": "100To1k", "3": "1kTo10k", "4": "10kTo100k", "5": "100kTo1M", "6": "1MTo10M", "7": "10MPlus"}
REVERSE_BUCKET = {"all": "all", "0To100": "1", "100To1k": "2", "1kTo10k": "3", "10kTo100k": "4", "100kTo1M": "5", "1MTo10M": "6", "10MPlus": "7"}
DEPTH = {
    "quote": "quoteLevel",
    "1": "depth1",
    "2": "depth2",
    "5": "depth5",
    "10": "depth10",
    "20": "depth20",
    "full": "fullbook",
}
GLOBAL_ORDERBOOK_DEPTH = {
    "1": "depth1",
    "2": "depth2",
    "5": "depth5",
    "10": "depth10",
    "20": "depth20",
}
REVERSE_DEPTH = {"quoteLevel": "quote", "depth1": "1", "depth2": "2", "depth5": "5", "depth10": "10", "depth20": "20", "fullbook": "full"}

INTERVALS = {
    "1m": 1 * 60,
    "5m": 5 * 60,
    "15m": 15 * 60,
    "1h": 60 * 60,
    "4h": 240 * 60,
    "1d": 1440 * 60,
    "1w": 10080 * 60,
    "1mt": 43200 * 60,
}

INTERVAL = {"1m": 1 * 60000, "5m": 5 * 60000, "15m": 15 * 60000, "1h": 60 * 60000, "4h": 240 * 60000, "1d": 1440 * 60000}

BINSIZE = {
    "1m": (1, "minute"),
    "5m": (5, "minute"),
    "15m": (15, "minute"),
    "1h": (1, "hour"),
    "4h": (4, "hour"),
    "1d": (1, "day"),
}

COLLECTION = {
    "TRADE": "trade",
    "GLB_CVD": "global_cvd",
    "GLB_FR": "global_funding_rate",
    "BID_ASK": "orderbook",
    "SLIPPAGE": "global_slippage",
    "GLB_BIDASK": "global_orderbook",
    "RW_BINANCE": "retail_vs_whale",
    "BVOL_DVOL": "volatility",
    "FEAR_GREED": "fear_greed",
    "OKX_MLR": "margin_lending_ratio",
    "GLB_OI": "global_open_interest",
    "GLSA": "global_long_short",
    "TOPLSP": "top_traders_ls_pos",
    "TOPLSA": "top_traders_ls_acc",
    "GLB_BT": "global_trade_bot",
    "GLB_TSTLMT": "global_limit_market_orders",
    "GLB_LOC": "global_limit_market_orders",
    "GLB_MOC": "global_limit_market_orders",
    "LM_ORDER": "global_limit_market_orders",
    "PDL": "previous_levels",
    "PWL": "previous_levels",
    "PML": "previous_levels",
    "GLB_TCPR": "global_transfer_of_contracts",
    "GLB_SLP": "global_slippage",
    "FNG": "fear_greed",
    "UBR": "user_bot_ratio",
    "P2P_PREMIUM": "p2p_premium",
    "GLB_NLS": "global_net_long_short",
    "BINANCE_RW": "retail_vs_whale",
    "GLB_LIQ": "global_liquidations",
    "BINANCE_RALS": "true_retail",
    "LIQ_LLLA": "liquidation_levels_long",
    "LIQ_LLSA": "liquidation_levels_short",
    "OKX_TTALD": "top_traders_avg_leverage_used",
    "OKX_TTALU": "top_traders_avg_leverage_used",
    "HBC_GLB_BIDASK": "hbc_global_orderbook",
}

valid_collections = {
    "binance_oi",
    "fear_greed",
    "global_long_short",
    "leaderboard",
    "liquidation_levels_threshold",
    "margin_lending_ratio",
    "p2p_premium",
    "previous_levels",
    "retail_vs_whale",
    "top_traders_avg_leverage_used",
    "top_traders_ls_acc",
    "top_traders_ls_pos",
    "true_retail",
    "twitter",
}

API_COLLECTION = {
    "slippage": "global_slippage",
    "buyVolume": "global_cvd",
    "sellVolume": "global_cvd",
    "volumeDelta": "global_cvd",
    "anchoredCVD": "global_cvd",
    "bidAsk": "orderbook",
    "bidAskRatio": "orderbook",
    "bidAskRatioDiff": "orderbook",
    "bidAskDelta": "orderbook",
    "combinedBook": "orderbook",
    "asksIncreaseDecrease": "orderbook",
    "bidsIncreaseDecrease": "orderbook",
    "bidsAskSpread": "orderbook",
    "openInterest": "global_open_interest",
    "openInterestDelta": "global_open_interest",
    "anchoredOIDelta": "global_open_interest",
    "klines": "trade",
    "botTracker": "global_trade_bot",
    "transferofcontracts": "global_transfer_of_contracts",
    "participationratio": "global_transfer_of_contracts",
    "marketOrderCount": "global_limit_market_orders",
    "marketOrderAverageSize": "global_limit_market_orders",
    "limitOrderCount": "global_limit_market_orders",
    "limitOrderAverageSize": "global_limit_market_orders",
    "pdLevels": "previous_levels",
    "pmLevels": "previous_levels",
    "pwLevels": "previous_levels",
    "fundingRate": "global_funding_rate",
    "topTraderAccounts": "top_traders_ls_acc",
    "anchoredTopTraderAccounts": "top_traders_ls_acc",
    "topTraderPositions": "top_traders_ls_pos",
    "anchoredTopTraderPositions": "top_traders_ls_pos",
    "globalAccounts": "global_long_short",
    "anchoredGlobalAccounts": "global_long_short",
    "netLongShort": "global_net_long_short",
    "netLongShortDelta": "global_net_long_short",
    "anchoredCLS": "global_net_long_short",
    "anchoredCLSD": "global_net_long_short",
    "whaleRetailDelta": "retail_vs_whale",
    "anchoredWhaleRetailDelta": "retail_vs_whale",
    "trueRetailLongShort": "true_retail",
    "bvol": "volatility",
    "dvol": "volatility",
    "marginLendingRatio": "margin_lending_ratio",
    "fearAndGreed": "fear_greed",
    "userBotRatio": "user_bot_ratio",
    "stablecoinPremiumP2P": "p2p_premium",
    "liquidation": "global_liquidations",
    "averageLeverageUsed": "top_traders_avg_leverage_used",
    "averageLeverageDelta": "top_traders_avg_leverage_used",
    "leaderboardNotionalProfit": "leaderboard",
    "leaderboardROEProfit": "leaderboard",
    "wbtcMintBurn": "orders",
    "liquidationHeatmap": "trade",
}


DATA_LIMIT_DAYS = {
    "yearly": {"1m": 1095, "5m": 1095, "15m": 1095, "1h": 1095, "4h": 1095, "1d": 1095, "12h": 1095, "3d": 1095, "7d": 1095, "3m": 1095, "6m": 1095, "1y": 1095, "2y": 1095},
    "monthly": {"1m": 90, "5m": 90, "15m": 90, "1h": 90, "4h": 90, "1d": 90, "12h": 90, "3d": 90, "7d": 90, "3m": 90, "6m": 90, "1y": 90, "2y": 90},
}

DATA_LIMIT = {"yearly": "3 years", "monthly": "3 months"}

LEVERAGE = ["l1", "l2", "l3", "l4", "l5"]

LOOKBACK_MAPPER = {"1d": "5m", "1m": "15m", "3m": "1h", "6m": "4h", "1y": "1d", "2y": "1d", "1mth": "15m", "3mth": "1h", "6mth": "4h", "7d": "5m", "3d": "5m", "12h": "1m", "1yr": "1d", "2yr": "1d"}

TIMEFRAME_MAPPING = {"12h": "1", "7d": "5", "3d": "5", "1mth": "15", "3mth": "1h", "6mth": "4h", "1m": "15", "3m": "1h", "6m": "4h", "1yr": "1d", "2yr": "1d", "1y": "1d", "2y": "1d"}

RELATIVE_SCALING_FACTOR = {"bitmex": 30000, "binance": 30000, "bybit": 50000}

POSITION = ["long", "short"]

LIQ_LEVERAGE = ["high", "medium", "low"]

SCALING = ["relative", "max"]

SNAPSHOT_BASE_PATH = {
    "/v2/globalAccounts",
    "/v2/anchoredGlobalAccounts",
    "/v2/fearAndGreed",
    "/v2/stablecoinPremiumP2P",
    "/v2/pdLevels",
    "/v2/pmLevels",
    "/v2/pwLevels",
    "/v2/topTraderAccounts",
    "/v2/topTraderPositions",
    "/v2/anchoredTopTraderAccounts",
    "/v2/anchoredTopTraderPositions",
    "/v2/trueRetailLongShort",
    "/v2/whaleRetailDelta",
    "/v2/anchoredWhaleRetailDelta",
    "/v2/averageLeverageUsed",
    "/v2/averageLeverageDelta",
    "/v2/marginLendingRatio",
}


exchange_mapping = {
    "arkham": "arkham_perp_stable",
    "arkhamspot": "arkham_spot",
    "binancecoinmargin": "binance_perp_coin",
    "binancespot": "binance_spot",
    "binance": "binance_perp_stable",
    "bitfinex": "bitfinex_perp_stable",
    "bitmex": "bitmex_perp_coin",
    "bybit": "bybit_perp_coin",
    "coinbase": "coinbase_spot",
    "deribit": "deribit_perp_stable",
    "gemini": "gemini_spot",
    "huobi": "huobi_perp_coin",
    "okx": "okx_perp_coin",
    "okxqtrly": "okx_qtrly",
    "phemex": "phemex_perp_stable",
}

MARKET_TYPE = {
    "spot": {"binancespot", "arkhamspot", "coinbase", "gemini"},
    "perpetuals": {
        "binance",
        "binancecoinmargin",
        "bitmex",
        "bybit",
        "deribit",
        "huobi",
        "okx",
        "bitfinex",
        "arkham",
        "phemex",
    },
    "perp_stable": {"arkham", "binance", "bitfinex", "deribit", "phemex"},
    "perp_coin": {
        "binancecoinmargin",
        "bitmex",
        "bybit",
        "huobi",
        "okx",
    },
    "all": {
        "arkham",
        "arkhamspot",
        "binance",
        "binancecoinmargin",
        "binancespot",
        "bitfinex",
        "bitmex",
        "bybit",
        "coinbase",
        "deribit",
        "gemini",
        "huobi",
        "okx",
        "okxqtrly",
        "phemex",
    },
}

ANCHOR_SECONDS = {
    "anchor_1h": 3600,
    "1h": 3600,
    "anchor_4h": 4 * 3600,
    "4h": 4 * 3600,
    "anchor_1d": 86400,
    "1d": 86400,
}

BUCKET_MAPPING = {
    "1m": "bucket_size_1",
    "5m": "bucket_size_5",
    "15m": "bucket_size_15",
    "1h": "bucket_size_1h",
    "4h": "bucket_size_4h",
    "1d": "bucket_size_1d",
}

LEVERAGE_MAP = {
    "high": "100",
    "medium": "50",
    "low": "25",
}
