from fastapi import Query
from pydantic import BaseModel, Field

from src.app.core.enums import MarketType, TradeType
from src.app.schemas.common.base_request import BaseRequestModel


class SlippageRequest(BaseRequestModel):
    marketTypes: MarketType = Field(Query("all", description="Please select the valid marketTypes (e.g. All, Spot, Perpetuals)."))
    tradeType: TradeType = Field(Query(default="all", description="Please select the valid tradeType (e.g. All, Buy, Sell, Delta)"))

    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class Slippage(BaseModel):
    openDate: int
    max: float
    averageMax: float
    total: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1676286000, "max": 53, "averageMax": 123, "total": -56}}


class SlippageMetadata(BaseModel):
    exchanges: list[str]

    class Config:
        json_schema_extra = {"example": {"exchanges": ["binance"]}}


class SlippageResponse(BaseModel):
    data: list[Slippage]
    metadata: SlippageMetadata

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1676286000, "max": 53, "averageMax": 123, "total": -56}], "metadata": {"exchanges": ["binance"]}}}
