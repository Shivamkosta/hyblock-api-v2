from fastapi import Query
from pydantic import BaseModel

from src.app.core.enums import AggregationType
from src.app.schemas.common.base_request import BaseRequestModel


class FundingRateRequest(BaseRequestModel):
    aggregationType: AggregationType = Query(
        "sum",
        description="Please select the aggregationType By Default Sum (e.g. Sum,Average).",
    )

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


class FundingRateResponse(BaseModel):
    openDate: int
    fundingRate: float
    indicativeFundingRate: float

    class Config:
        json_schema_extra = {
            "example": {
                "openDate": 1665047820,
                "fundingRate": 0.0001436,
                "indicativeFundingRate": 0.0007355,
            }
        }
