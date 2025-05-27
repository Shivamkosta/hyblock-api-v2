from fastapi import Query
from pydantic import BaseModel, Field

from src.app.core.enums import Anchor
from src.app.schemas.common.base_request import BaseRequestModel


class GlobalAccountRequest(BaseRequestModel):
    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class AnchoredGlobalAccountsRequest(BaseRequestModel):
    anchor: Anchor = Field(
        Query(
            default="1d",
            description="Please enter the anchor period (e.g. 1d, 1h, 4h). If you do not enter any value the default will be '1d'.",
        )
    )

    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class GlobalAccounts(BaseModel):
    openDate: int
    longPct: float
    shortPct: float
    lsRatio: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1691657100, "longPct": 54.87, "shortPct": 45.129, "lsRatio": 1.2158}}


class GlobalAccountsMetadata(BaseModel):
    exchanges: list[str]

    class Config:
        json_schema_extra = {"example": {"exchanges": ["binance"]}}


class GlobalAccountsResponse(BaseModel):
    data: list[GlobalAccounts]
    metadata: GlobalAccountsMetadata

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1691657100, "longPct": 54.87, "shortPct": 45.129, "lsRatio": 1.2158}], "metadata": {"exchanges": ["binance"]}}}


class AnchoredGlobalAccounts(BaseModel):
    openDate: int
    cumulativeLongPct: float
    cumulativeShortPct: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1735603200, "cumulativeLongPct": 0, "cumulativeShortPct": 0}}


class AnchoredGlobalAccountsResponse(BaseModel):
    data: list[AnchoredGlobalAccounts]
    metadata: GlobalAccountsMetadata

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1735603200, "cumulativeLongPct": 0, "cumulativeShortPct": 0}], "metadata": {"exchanges": ["binance"]}}}
