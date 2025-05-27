from fastapi import Query
from pydantic import BaseModel, Field

from src.app.core.enums import Anchor
from src.app.schemas.common.base_request import BaseRequestModel


class LiquidationLevelsRequest(BaseRequestModel):
    anchor: Anchor = Field(
        Query(
            default="1d",
            description="Please enter the anchor period (e.g. 1d, 1h, 4h). If you do not enter any value the default will be '1d'.",
        )
    )
    level: str = Field(
        Query(
            default="longs",
            description="Please enter the level (e.g. longs, shorts). If you do not enter any value the default will be 'longs'.",
        )
    )

    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class LiquidationLevelsDeltaCountAndSizeRequest(BaseRequestModel):
    anchor: Anchor = Field(
        Query(
            default="1d",
            description="Please enter the anchor period (e.g. 1d, 1h, 4h). If you do not enter any value the default will be '1d'.",
        )
    )

    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class LiquidationLevelsCount(BaseModel):
    openDate: int
    longLiqLevelCount: float
    shortLiqLevelCount: float
    liqLevelCountDelta: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1698326940, "longLiqLevelCount": 44, "shortLiqLevelCount": 40, "liqLevelCountDelta": 4}}


class LiquidationLevelsMetadata(BaseModel):
    exchanges: list[str]

    class Config:
        json_schema_extra = {"example": {"exchanges": ["binance"]}}


class LiquidationLevelsCountResponse(BaseModel):
    data: list[LiquidationLevelsCount]
    metadata: LiquidationLevelsMetadata

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1698326940, "longLiqLevelCount": 44, "shortLiqLevelCount": 40, "liqLevelCountDelta": 4}], "metadata": {"exchanges": ["binance"]}}}


class LiquidationLevelsSize(BaseModel):
    openDate: int
    longLiqLevelSize: float
    shortLiqLevelSize: float
    liqLevelSizeDelta: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1698326940, "longLiqLevelSize": 2500000, "shortLiqLevelSize": 1000000, "liqLevelSizeDelta": 1000000}}


class LiquidationLevelsSizeResponse(BaseModel):
    data: list[LiquidationLevelsSize]
    metadata: LiquidationLevelsMetadata

    class Config:
        json_schema_extra = {
            "example": {"data": [{"openDate": 1698326940, "longLiqLevelSize": 2500000, "shortLiqLevelSize": 1000000, "liqLevelSizeDelta": 1000000}], "metadata": {"exchanges": ["binance"]}}
        }
