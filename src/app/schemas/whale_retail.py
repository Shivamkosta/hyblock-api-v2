from fastapi import Query
from pydantic import BaseModel, Field

from src.app.core.enums import Anchor
from src.app.schemas.common.base_request import BaseRequestModel


class WhaleRetailRequest(BaseRequestModel):
    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class AnchoredWhaleRetailRequest(BaseRequestModel):
    anchor: Anchor = Field(
        Query(
            default="1d",
            description="Please enter the anchor period (e.g. 1d, 1h, 4h). If you do not enter any value the default will be '1d'.",
        )
    )

    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class WhaleRetailDelta(BaseModel):
    openDate: int
    whaleRetailDelta: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1683417600, "whaleRetailDelta": 5.805907172995783}}


class WhaleRetailDeltaResponse(BaseModel):
    data: list[WhaleRetailDelta]


class AnchoredWhaleRetailDelta(BaseModel):
    openDate: int
    cumulativeWhaleRetailDelta: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1735344000, "cumulativeWhaleRetailDelta": 0}}


class AnchoredWhaleRetailDeltaResponse(BaseModel):
    data: list[AnchoredWhaleRetailDelta]
