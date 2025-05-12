from enum import Enum


class Indicators(str, Enum):
    BYBIT_NLS = "BYBIT_NLS"
    TRADE = "TRADE"
    GLB_CVD = "GLB_CVD"
    GLB_SLP = "GLB_SLP"
    BID_ASK = "BID_ASK"
    GLB_BIDASK = "GLB_BIDASK"
    BINANCE_RW = "BINANCE_RW"
    BVOL_DVOL = "BVOL_DVOL"
    FNG = "FNG"
    OKX_MLR = "OKX_MLR"
    GLB_OI = "GLB_OI"
    GLSA = "GLSA"
    HUOBI_GLSP = "HUOBI_GLSP"
    TOPLSA = "TOPLSA"
    TOPLSP = "TOPLSP"
    OKX_GLSA = "OKX_GLSA"
    OKX_TTLSA = "OKX_TTLSA"
    GLB_TOC = "GLB_TOC"
    GLB_TCPR = "GLB_TCPR"
    GLB_LOC = "GLB_LOC"
    GLB_MOC = "GLB_MOC"
    GLB_LOS = "GLB_LOS"
    GLB_MOS = "GLB_MOS"
    BSP = "BSP"
    LOS = "LOS"
    MTS = "MTS"
    TSD = "TSD"
    BINANCE_RALS = "BINANCE_RALS"
    OKX_P2P = "P2P_PREMIUM"
    HUOBI_GLSA = "HUOBI_GLSA"
    GLB_NLS = "GLB_NLS"
    OKX_TTALD = "OKX_TTALD"
    OKX_TTALU = "OKX_TTALU"
    GLB_FR = "GLB_FR"
    LIQ_LLL = "LIQ_LLL"
    LIQ_LLS = "LIQ_LLS"
    LIQ_LLLA = "LIQ_LLLA"
    LIQ_LLSA = "LIQ_LLSA"
    GLB_BT = "GLB_BT"
    GLB_LIQ = "GLB_LIQ"
    GLB_TWEET_COUNT = "GLB_TWEET_COUNT"
    PDL = "PDL"
    PWL = "PWL"
    PML = "PML"
    WBTC = "WBTC"
    OKX_RW = "OKX_RW"
    UBR = "UBR"
    LDR_NOTIONAL = "LDR_NOTIONAL"
    LDR_ROE = "LDR_ROE"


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
    BITMEX = "BITMEX"
    WBTC = "WBTC"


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
    HUNDRED = 100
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


class Lookback(str, Enum):
    TWELVE_HOUR = "12h"
    SEVEN_DAY = "7d"
    ONE_MON = "1m"
    THREE_MON = "3m"
    SIX_MON = "6m"
    ONE_YEAR = "1y"
    TWO_YEAR = "2y"

    @classmethod
    def _missing_(cls, value: str):
        """Called when an invalid Enum value is provided."""
        value = value.lower()  # Convert input to lowercase
        for item in cls:
            if item.value == value:
                return item
        return None


class Scaling(str, Enum):
    RELATIVE = "relative"
    MAX = "max"

    @classmethod
    def _missing_(cls, value: str):
        """Called when an invalid Enum value is provided."""
        value = value.lower()  # Convert input to lowercase
        for item in cls:
            if item.value == value:
                return item
        return None


class Lookback_Oi_Profile(str, Enum):
    DAY = "d"
    MONTH = "mo"
    WEEK = "w"
    QTR = "qtr"

    @classmethod
    def _missing_(cls, value: str):
        """Called when an invalid Enum value is provided."""
        value = value.lower()  # Convert input to lowercase
        for item in cls:
            if item.value == value:
                return item
        return None


class ProfileType_OI(str, Enum):
    OI_DELTA = "oidelta"
    OPEN_POSITION = "openpositions"

    @classmethod
    def _missing_(cls, value: str):
        """Called when an invalid Enum value is provided."""
        value = value.lower()  # Convert input to lowercase
        for item in cls:
            if item.value == value:
                return item
        return None


class ProfileType_Volume(str, Enum):
    VOLUME = "volume"
    VOLUME_DELTA = "volumedelta"

    @classmethod
    def _missing_(cls, value: str):
        """Called when an invalid Enum value is provided."""
        value = value.lower()  # Convert input to lowercase
        for item in cls:
            if item.value == value:
                return item
        return None


class Precision(str, Enum):
    ZERO = "0"
    ONE = "1"
    TWO = "2"
    THREE = "3"
    FOUR = "4"
    FIVE = "5"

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
