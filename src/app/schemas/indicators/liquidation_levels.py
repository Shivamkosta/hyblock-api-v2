from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from src.app.core.constants import exchange_mapping
from src.app.core.enums import Anchor
from src.app.schemas.common.base_request import BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class LiquidationLevelsRequest(BaseRequestModel):
    anchor: Anchor = Field(
        Query(
            default=Anchor.ONE_DAY.value,
            description='Please select the valid anchor period, If you do not select any value the default will be `"1d"`. <br> `1h`: `1 hour` <br> `4h`: `4 hours` <br> `1d`: `1 day`',
        )
    )
    level: str = Field(
        Query(
            default="longs",
            description="Please enter the level (e.g. longs, shorts). If you do not enter any value the default will be 'longs'.",
        )
    )

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class LiquidationLevelsDeltaCountAndSizeRequest(BaseRequestModel):
    exchange: str = Field(
        Query(
            default=...,
            description="Please enter the valid exchange, you can enter single. All the supported exchanges with their respective coins can be fetched via `/catalog` endpoint.",
        )
    )
    anchor: Anchor = Field(
        Query(
            default=Anchor.ONE_DAY.value,
            description='Please select the valid anchor period, If you do not select any value the default will be `"1d"`. <br> `1h`: `1 hour` <br> `4h`: `4 hours` <br> `1d`: `1 day`',
        )
    )

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class LiquidationLevelsCount(BaseModel):
    openDate: int
    longLiqLevelCount: float
    shortLiqLevelCount: float
    liqLevelCountDelta: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1698326940, "longLiqLevelCount": 44, "shortLiqLevelCount": 40, "liqLevelCountDelta": 4}})


class AnchoredLiqLevelsCountResponse(BaseModel):
    data: list[LiquidationLevelsCount]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={
            "example": {"data": [{"openDate": 1698326940, "longLiqLevelCount": 44, "shortLiqLevelCount": 40, "liqLevelCountDelta": 4}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}
        }
    )


class LiquidationLevelsSize(BaseModel):
    openDate: int
    longLiqLevelSize: float
    shortLiqLevelSize: float
    liqLevelSizeDelta: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1698326940, "longLiqLevelSize": 2500000, "shortLiqLevelSize": 1000000, "liqLevelSizeDelta": 1000000}})


class AnchoredLiqLevelsSizeResponse(BaseModel):
    data: list[LiquidationLevelsSize]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "data": [{"openDate": 1757937600, "longLiqLevelSize": 2260055193.931666, "shortLiqLevelSize": 1444238247.181188, "liqLevelSizeDelta": 815816946.7504778}],
                "metadata": {"exchanges": [exchange_mapping["binance"]]},
            }
        }
    )
