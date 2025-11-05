from enum import Enum

from src.app.core.constants import exchange_mapping


class CaseInsensitiveStrEnum(str, Enum):
    @classmethod
    def _missing_(cls, value):
        if isinstance(value, str):
            value_lower = value.strip().lower()
            for item in cls:
                if item.value.lower() == value_lower:
                    return item
        return None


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
    LM_ORDER = "LM_ORDER"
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
    HBC_GLB_BIDASK = "HBC_GLB_BIDASK"


class Interval(CaseInsensitiveStrEnum):
    ONE_MINUTE = "1m"
    FIVE_MINUTES = "5m"
    FIFTEEN_MINUTES = "15m"
    ONE_HOUR = "1h"
    FOUR_HOURS = "4h"
    ONE_DAY = "1d"


class Database(str, Enum):
    ANALYTICS_DATA = "ANALYTICS_DATA"
    USERDB = "USERDB"
    SETTINGS = "SETTINGS"
    BITMEX = "BITMEX"
    WBTC = "WBTC"


class Exchange(CaseInsensitiveStrEnum):
    BITMEX = exchange_mapping["bitmex"]
    BINANCE = exchange_mapping["binance"]
    BYBIT = exchange_mapping["bybit"]


class Coin(CaseInsensitiveStrEnum):
    BTC = "btc"
    ETH = "eth"
    # Add more coins if necessary


class Limit(int, Enum):
    FIVE = 5
    TEN = 10
    TWENTY = 20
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


class Anchor(CaseInsensitiveStrEnum):
    NONE = "None"
    ONE_DAY = "1d"
    ONE_HOUR = "1h"
    FOUR_HOUR = "4h"


class MarketType(CaseInsensitiveStrEnum):
    ALL = "all"
    SPOT = "spot"
    PERPETUALS = "perpetuals"


class MaketTypePerpStable(CaseInsensitiveStrEnum):
    ALL = "all"
    PERP_STABLE = "perp_stable"
    PERP_COIN = "perp_coin"


class BucketSize(CaseInsensitiveStrEnum):
    ALL = "all"
    BUCKET_1 = "1"
    BUCKET_2 = "2"
    BUCKET_3 = "3"
    BUCKET_4 = "4"
    BUCKET_5 = "5"
    BUCKET_6 = "6"
    BUCKET_7 = "7"


class Lookback(CaseInsensitiveStrEnum):
    TWELVE_HOUR = "12h"
    ONE_DAY = "1d"
    THREE_DAY = "3d"
    SEVEN_DAY = "7d"
    ONE_MON = "1m"
    THREE_MON = "3m"
    SIX_MON = "6m"
    ONE_YEAR = "1y"
    TWO_YEAR = "2y"


class LookbackPositionHeatmap(CaseInsensitiveStrEnum):
    TWELVE_HOUR = "12h"
    ONE_DAY = "1d"
    THREE_DAY = "3d"
    SEVEN_DAY = "7d"
    ONE_MON = "1m"
    THREE_MON = "3m"
    SIX_MON = "6m"
    ONE_YEAR = "1y"
    TWO_YEAR = "2y"


class GraphTypePositionHeatmap(CaseInsensitiveStrEnum):
    NET_LONGS = "netLongs"
    NET_SHORTS = "netShorts"
    LONG_SHORT_DELTA = "netLongShortDelta"
    OPEN_INTEREST = "openInterest"


class Scaling(CaseInsensitiveStrEnum):
    RELATIVE = "relative"
    MAX = "max"


class LookbackOiProfile(CaseInsensitiveStrEnum):
    D = "d"
    W = "w"
    M = "m"
    Q = "qtr"
    Y = "y"
    D1 = "1d"
    D7 = "7d"
    D30 = "30d"
    D90 = "90d"
    D365 = "365d"

    @classmethod
    def __get_pydantic_json_schema__(cls, core_schema, handler):
        schema = handler(core_schema)
        schema["title"] = "Lookback"
        return schema


class ProfilesType(CaseInsensitiveStrEnum):
    NET_LONGS = "netLongs"
    NET_SHORTS = "netShorts"
    NET_LONG_SHORT_DELTA = "netLongShortDelta"

    OI_DELTA = "openInterestDelta"
    OPEN_POSITION = "openPositions"

    BUY_SELL = "buySell"
    VOLUME = "volume"
    VOLUME_DELTA = "volumeDelta"

    LIQUIDATION = "liquidations"
    LIQUIDATION_DELTA = "liquidationDelta"

    @classmethod
    def __get_pydantic_json_schema__(cls, core_schema, handler):
        schema = handler(core_schema)
        schema["title"] = "ProfileType"
        return schema


class Precision(CaseInsensitiveStrEnum):
    ZERO = "0"
    ONE = "1"
    TWO = "2"
    THREE = "3"
    FOUR = "4"
    FIVE = "5"


class AggregationType(CaseInsensitiveStrEnum):
    SUM = "sum"
    AVERAGE = "average"


class SortType(CaseInsensitiveStrEnum):
    ASC = "asc"
    DESC = "desc"


class TradeType(CaseInsensitiveStrEnum):
    ALL = "all"
    BUY = "buy"
    SELL = "sell"
    DELTA = "delta"


class Leverage(CaseInsensitiveStrEnum):
    All = "all"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Position(CaseInsensitiveStrEnum):
    ALL = "all"
    LONG = "long"
    SHORT = "short"


class Tier(CaseInsensitiveStrEnum):
    ONE = "1"
    TWO = "2"
    THREE = "3"


class Normalize(CaseInsensitiveStrEnum):
    TRUE = "true"
    FALSE = "false"


class OHLCGraph(CaseInsensitiveStrEnum):
    BINANCE = "binance_perp_stable"
    BYBIT = "bybit_perp_coin"
    BITMEX = "bitmex_perp_coin"


class AdvanceFilter(CaseInsensitiveStrEnum):
    NONE = "none"
    NORMALIZE = "normalize"
    ANCHOR_1H = "anchor_1h"
    ANCHOR_4H = "anchor_4h"
    ANCHOR_1D = "anchor_1d"


class AdvanceFilterWithoutAnchor(CaseInsensitiveStrEnum):
    NONE = "none"
    NORMALIZE = "normalize"


class AdvanceFilterWithoutNormalize(CaseInsensitiveStrEnum):
    NONE = "none"
    ANCHOR_1H = "anchor_1h"
    ANCHOR_4H = "anchor_4h"
    ANCHOR_1D = "anchor_1d"
