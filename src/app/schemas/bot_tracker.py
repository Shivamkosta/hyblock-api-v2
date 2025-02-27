from fastapi import Query
from pydantic import BaseModel

from src.app.core.enums import MarketType
from src.app.schemas.common.base_request import BaseRequestModel


class BotTrackerRequest(BaseRequestModel):
    marketTypes: MarketType = Query("all", description="Please select the valid marketTypes (e.g. All, Spot, Perpetuals).")

    class Config:
        json_schema_extra = {
            "example": {
                "exchange": "binance",
                "coin": "BTC",
                "timeframe": "1m",
                "limit": 50,
            }
        }

    pass


class BotTracker(BaseModel):
    openDate: int
    total: float
    buy: float
    sell: float
    delta: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1691658180, "total": 3, "buy": 3, "sell": 0, "delta": 3}}
