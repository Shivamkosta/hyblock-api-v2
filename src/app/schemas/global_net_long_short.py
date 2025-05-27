from fastapi import Query
from pydantic import BaseModel, Field

from src.app.core.enums import Anchor
from src.app.schemas.common.base_request import BaseRequestModel


class GlobalNetLongShortRequest(BaseRequestModel):
    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class AnchoredGlobalLongShortRequest(BaseRequestModel):
    anchor: Anchor = Field(
        Query(
            default="1d",
            description="Please enter the anchor period (e.g. 1d, 1h, 4h). If you do not enter any value the default will be '1d'.",
        )
    )

    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class GlobalNetLongShort(BaseModel):
    openDate: int
    netLongs: float
    netShorts: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1691895600, "netLongs": 143148.06752739966, "netShorts": 1380851.9324726004}}


class GlobalNetLongShortMetadata(BaseModel):
    exchanges: list[str]

    class Config:
        json_schema_extra = {"example": {"exchanges": ["binance"]}}


class GlobalNetLongShortResponse(BaseModel):
    data: list[GlobalNetLongShort]
    metadata: GlobalNetLongShortMetadata

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1691895600, "netLongs": 143148.06752739966, "netShorts": 1380851.9324726004}], "metadata": {"exchanges": ["binance"]}}}


class GlobalNetLongShortDelta(BaseModel):
    openDate: int
    netLongShortDelta: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1691747820, "netLongShortDelta": -1680200}}


class GlobalNetLongShortDeltaResponse(BaseModel):
    data: list[GlobalNetLongShortDelta]
    metadata: GlobalNetLongShortMetadata

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1691747820, "netLongShortDelta": -1680200}], "metadata": {"exchanges": ["binance"]}}}


class AnchoredCLSD(BaseModel):
    openDate: int
    cumulativeLongShortDelta: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1731499200, "cumulativeLongShortDelta": -695096.796802564}}


class AnchoredCLSDResponse(BaseModel):
    data: list[AnchoredCLSD]
    metadata: GlobalNetLongShortMetadata

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1731499200, "cumulativeLongShortDelta": -695096.796802564}], "metadata": {"exchanges": ["binance"]}}}


class AnchoredCLS(BaseModel):
    openDate: int
    cumulativeNetLongs: float
    cumulativeNetShorts: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1731110400, "cumulativeNetLongs": -12209539.330233138, "cumulativeNetShorts": 10690860.669766858}}


class AnchoredCLSResponse(BaseModel):
    data: list[AnchoredCLS]
    metadata: GlobalNetLongShortMetadata

    class Config:
        json_schema_extra = {
            "example": {"data": [{"openDate": 1731110400, "cumulativeNetLongs": -12209539.330233138, "cumulativeNetShorts": 10690860.669766858}], "metadata": {"exchanges": ["binance"]}}
        }
