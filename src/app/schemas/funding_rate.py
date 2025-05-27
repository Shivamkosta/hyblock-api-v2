from fastapi import Query
from pydantic import BaseModel, Field

from src.app.core.enums import AggregationType
from src.app.schemas.common.base_request import BaseRequestModel


class FundingRateRequest(BaseRequestModel):
    aggregationType: AggregationType = Field(
        Query(
            "sum",
            description="Please select the aggregationType By Default Sum (e.g. Sum,Average).",
        )
    )

    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class FundingRate(BaseModel):
    openDate: int
    fundingRate: float
    indicativeFundingRate: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1665047820, "fundingRate": 0.0001436, "indicativeFundingRate": 0.0007355}}


class FundingRateMetadata(BaseModel):
    exchanges: list[str]

    class Config:
        json_schema_extra = {"example": {"exchanges": ["binance"]}}


class FundingRateResponse(BaseModel):
    data: list[FundingRate]
    metadata: FundingRateMetadata

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1665047820, "fundingRate": 0.0001436, "indicativeFundingRate": 0.0007355}], "metadata": {"exchanges": ["binance"]}}}
