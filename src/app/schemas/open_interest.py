from fastapi import Query
from pydantic import BaseModel, Field

from src.app.core.enums import Anchor
from src.app.schemas.common.base_request import BaseRequestModel


class OpenInterestRequest(BaseRequestModel):
    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class AnchoredOIDeltaRequest(BaseRequestModel):
    anchor: Anchor = Field(
        Query(
            default="1d",
            description="Please enter the anchor period (e.g. 1d, 1h, 4h). If you do not enter any value the default will be '1d'.",
        )
    )

    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}


class OpenInterest(BaseModel):
    openDate: int
    open: float
    low: float
    high: float
    close: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1665047820, "open": 3298101915.6755, "low": 3297517559.4792995, "high": 3297517559.4792995, "close": 3297517559.4792995}}


class OpenInterestMetadata(BaseModel):
    exchanges: list[str]

    class Config:
        json_schema_extra = {"example": {"exchanges": ["binance"]}}


class OpenInterestResponse(BaseModel):
    data: list[OpenInterest]
    metadata: OpenInterestMetadata

    class Config:
        json_schema_extra = {
            "example": {
                "data": [{"openDate": 1665047820, "open": 3298101915.6755, "low": 3297517559.4792995, "high": 3297517559.4792995, "close": 3297517559.4792995}],
                "metadata": {"exchanges": ["binance"]},
            }
        }


class OpenInterestDelta(BaseModel):
    openDate: int
    openInterestDelta: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1665047820, "openInterestDelta": -390976.8887000084}}


class OpenInterestDeltaResponse(BaseModel):
    data: list[OpenInterestDelta]
    metadata: OpenInterestMetadata

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1665047820, "openInterestDelta": -390976.8887000084}], "metadata": {"exchanges": ["binance"]}}}


class AnchoredOIDelta(BaseModel):
    openDate: int
    cumulativeOIDelta: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1731110400, "cumulativeOIDelta": -174231946.92699814}}


class AnchoredOIDeltaResponse(BaseModel):
    data: list[AnchoredOIDelta]
    metadata: OpenInterestMetadata

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1731110400, "cumulativeOIDelta": -174231946.92699814}], "metadata": {"exchanges": ["binance"]}}}
