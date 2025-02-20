from fastapi import Query

from src.app.core.enums import AggregationType, MarketType
from src.app.schemas.common.base_request import BaseRequestModel
from pydantic import BaseModel


class FundingRateRequest(BaseRequestModel):
    aggregationType: AggregationType = Query("sum",description="Please select the aggregationType By Default Sum (e.g. Sum,Average).")
    marketTypes: MarketType = Query("all", description="Please select the valid marketTypes (e.g. All, Spot, Perpetuals).")

    class Config:
        json_schema_extra = {
            "example": {
                "exchange": "binance",
                "coin": "BTC",
                "timeframe": "1m",
                "limit": 50
            }
        }
    pass

class FundingRateResponse(BaseModel):
    openDate: int
    fundingRate: float
    indicativeFundingRate: float

    class Config:
        json_schema_extra = {
            "example": {
              "openDate": 1665047820,
              "fundingRate": 0.0001436,
              "indicativeFundingRate": 0.0007355
            }
        }