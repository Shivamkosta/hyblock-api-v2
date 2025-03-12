ALLOWED_EXCHANGES = ["binance", "coinbase", "kraken"]
ALLOWED_COINS = ["BTC", "ETH", "XRP", "LTC"]
ALLOWED_TIMEFRAMES = ["1m", "5m", "15m", "1h", "4h", "1d", "1w", "1mt"]
ALLOWED_LIMITS = [5, 10, 20, 50, 100, 200, 500, 1000]
ANCHORED_SECONDS = {"1h": 3600, "4h": 4 * 3600, "1d": 24 * 3600}
BUCKET = {
    "all": "all",
    "1": "0To100",
    "2": "100To1k",
    "3": "1kTo10k",
    "4": "10kTo100k",
    "5": "100kTo1M",
    "6": "1MTo10M",
    "7": "10MPlus",
}
DEPTH = {
    "quote": "quoteLevel",
    "1": "depth1",
    "2": "depth2",
    "5": "depth5",
    "10": "depth10",
    "20": "depth20",
    "full": "fullbook",
}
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
    "GLSP": "top_traders_ls_pos",
    "GLB_BT": "global_trade_bot",
    "GLB_TSTLMT": "global_limit_market_orders",
    "PL": "previous_levels",
    "GLB_TCPR": "global_transfer_of_contracts",
    "GLB_SLP": "global_slippage",
    "FNG": "fear_greed",
    "UBR": "user_bot_ratio",
    "OKX_P2P": "p2p_premium",
    "GLB_NLS": "global_net_long_short",
    "BINANCE_RW": "retail_vs_whale",
    "GLB_LIQ": "global_liquidations",
}

DATA_LIMIT_DAYS = {
    "yearly": {
        "1m": 1095,
        "5m": 1095,
        "15m": 1095,
        "1h": 1095,
        "4h": 1095,
        "1d": 1095,
    },
    "monthly": {"1m": 90, "5m": 90, "15m": 90, "1h": 90, "4h": 90, "1d": 90},
}

DATA_LIMIT = {"yearly": "3 years", "monthly": "3 months"}

MARKET_TYPE = {
    "spot": {"binancespot", "coinbase", "gemini"},
    "perpetuals": {
        "binance",
        "binancecoinmargin",
        "bitmex",
        "bybit",
        "deribit",
        "huobi",
        "okx",
        "bitfinex",
    },
    "all": {
        "binance",
        "binancespot",
        "binancecoinmargin",
        "bitmex",
        "bitfinex",
        "bybit",
        "coinbase",
        "deribit",
        "huobi",
        "okx",
        "okxqtrly",
        "gemini",
    },
}
