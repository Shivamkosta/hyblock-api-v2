from fastapi import Query
from pydantic import BaseModel

from src.app.schemas.common.base_request import BaseRequestModel


class LiquidationLevelsRequest(BaseRequestModel):
    anchor: str = Query(
        default="1d",
        description="Please enter the anchor period (e.g. 1d, 1h, 4h). If you do not enter any value the default will be '1d'.",
    )
    level: str = Query(
        default="longs",
        description="Please enter the level (e.g. longs, shorts). If you do not enter any value the default will be 'longs'.",
    )

    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class LiquidationLevelsDeltaCountAndSizeRequest(BaseRequestModel):
    anchor: str = Query(
        default="1d",
        description="Please enter the anchor period (e.g. 1d, 1h, 4h). If you do not enter any value the default will be '1d'.",
    )

    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class LiquidationLevelsCount(BaseModel):
    openDate: int
    totalCount: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1698326940, "totalCount": 84}}


class LiquidationLevelsCountResponse(BaseModel):
    data: list[LiquidationLevelsCount]


class LiquidationLevelsSize(BaseModel):
    openDate: int
    totalSize: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1698326940, "totalSize": 13639435230.2304}}


class LiquidationLevelsSizeResponse(BaseModel):
    data: list[LiquidationLevelsSize]
