ALLOWED_EXCHANGES = ["binance", "coinbase", "kraken"]
ALLOWED_COINS = ["BTC", "ETH", "XRP", "LTC"]
ALLOWED_TIMEFRAMES = ["1m", "5m", "15m", "1h", "4h", "1d", "1w", '1mt']
ALLOWED_LIMITS = [5, 10, 20, 50, 100, 200, 500, 1000]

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
    "BID_ASK": "orderbook",
    "SLIPPAGE": "global_slippage",
    "GLB_BIDASK": "global_orderbook",
    "RW_BINANCE": "retail_vs_whale",
    "BVOL_DVOL": "volatility",
    "FEAR_GREED": "fear_greed",
    "OKX_MLR": "margin_lending_ratio",
    "GLB_OI": "binance_oi",
}

DATA_LIMIT_DAYS = {
    "yearly": {"1m": 1095, "5m": 1095, "15m": 1095, "1h": 1095, "4h": 1095, "1d": 1095},
    "monthly": {"1m": 90, "5m": 90, "15m": 90, "1h": 90, "4h": 90, "1d": 90}
}

DATA_LIMIT = {
    "yearly": "3 years",
    "monthly": "3 months"
}
