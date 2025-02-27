from enum import Enum


class Indicators(str, Enum):
    TRADE = "TRADE"
    GLB_CVD = "GLB_CVD"
    GLB_TSTLMT = "GLB_TSTLMT"
    GLB_TSTMKT = "GLB_TSTMKT"
    GLB_BT = "GLB_BT"
    GLSA = ("GLSA",)
    GLSP = ("GLSP",)
    GLB_FR = "GLB_FR"
    UBR = "UBR"
    GLB_LIQ = "GLB_LIQ"
    BID_ASK = "BID_ASK"
    GLB_BIDASK = "GLB_BIDASK"
    FNG = "FNG"
    OKX_MLR = "OKX_MLR"
    OKX_P2P = "OKX_P2P"
    OKX_GLSA = "OKX_GLSA"
    OKX_TTLSA = "OKX_TTLSA"
    HUOBI_GLSA = "HUOBI_GLSA"
    BINANCE_RALS = "BINANCE_RALS"
    BINANCE_RW = "BINANCE_RW"
    GLB_NLS = "GLB_NLS"
    BYBIT_NLS = "BYBIT_NLS"
    BVOL_DVOL = "BVOL_DVOL"
    OKX_RW = "OKX_RW"
    OKX_TTALD = "OKX_TTALD"
    OKX_TTALU = "OKX_TTALU"
    PL = "PL"
    GLB_SLP = "GLB_SLP"
    GLB_TCPR = "GLB_TCPR"
    GLB_OI = "GLB_OI"
    GLB_PR = "GLB_PR"
    GLB_ACLCD = "GLB_ACLCD"


class Interval(str, Enum):
    ONE_MINUTE = "1m"
    FIVE_MINUTES = "5m"
    FIFTEEN_MINUTES = "15m"
    ONE_HOUR = "1h"
    FOUR_HOURS = "4h"
    ONE_DAY = "1d"
    ONE_WEEK = "1w"
    ONE_MONTH = "1mt"

    # ✅ Override `__new__` to make it case-insensitive
    @classmethod
    def _missing_(cls, value: str):
        """Called when an invalid Enum value is provided."""
        value = value.lower()  # Convert input to lowercase
        for item in cls:
            if item.value == value:
                return item
        return None


class Dbs(str, Enum):
    ANALYTICS_DATA = "ANALYTICS_DATA"
    USERDB = "USERDB"
    SETTINGS = "SETTINGS"


class Exchange(str, Enum):
    BITMEX = "bitmex"
    BINANCE = "binance"
    BYBIT = "bybit"
    # Add more exchanges if necessary


class Coin(str, Enum):
    BTC = "btc"
    ETH = "eth"
    # Add more coins if necessary


class Limit(int, Enum):
    FIVE = 5
    TEN = 10
    FIFTY = 50
    FIVE_HUNDRED = 500
    THOUSAND = 1000
    # Add more limits if necessary


class Bucket(int, Enum):
    ZERO = 0
    ONE = 1
    TWO = 2
    THREE = 3
    FOUR = 4
    FIVE = 5
    SIX = 6
    SEVEN = 7
    # Add more if necessary


class Anchor(str, Enum):
    ONE_DAY = "1d"
    ONE_HOUR = "1h"
    FOUR_HOUR = "4h"

    # ✅ Override `__new__` to make it case-insensitive
    @classmethod
    def _missing_(cls, value: str):
        """Called when an invalid Enum value is provided."""
        value = value.lower()  # Convert input to lowercase
        for item in cls:
            if item.value == value:
                return item
        return None


class MarketType(str, Enum):
    ALL = "all"
    SPOT = "spot"
    PERPETUALS = "perpetuals"

    # ✅ Override `__new__` to make it case-insensitive
    @classmethod
    def _missing_(cls, value: str):
        """Called when an invalid Enum value is provided."""
        value = value.lower()  # Convert input to lowercase
        for item in cls:
            if item.value == value:
                return item
        return None


class AggregationType(str, Enum):
    SUM = "sum"
    AVERAGE = "average"

    # ✅ Override `__new__` to make it case-insensitive
    @classmethod
    def _missing_(cls, value: str):
        """Called when an invalid Enum value is provided."""
        value = value.lower()  # Convert input to lowercase
        for item in cls:
            if item.value == value:
                return item
        return None


class TradeType(str, Enum):
    ALL = ("all",)
    BUY = "buy"
    SELL = "sell"
    DELTA = "delta"
