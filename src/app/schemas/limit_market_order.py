from fastapi import Query
from pydantic import BaseModel, Field, field_validator

from src.app.core.constants import BUCKET
from src.app.core.enums import MarketType
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.schemas.common.base_request import BaseRequestModel

min_depth = 1


class LimitMarketOrderRequest(BaseRequestModel):
    marketTypes: MarketType = Field(Query("all", description="Please select the valid marketTypes (e.g. All, Spot, Perpetuals)."))
    bucket: str = Field(Query("all", description="You can enter one or multiple buckets with comma separated, you can add the buckets. so if user types in 1,2,3 it will do 1+2+3 as a sum."))

    @field_validator("bucket")
    def check_bucket(cls, value):
        bucket_list = [b.strip() for b in value.split(",")]
        for idx, buc in enumerate(bucket_list):
            if buc not in BUCKET:
                raise_http_exception(
                    status_code=422,
                    error_code="INVALID_INPUT",
                    message=f"{buc} is not a valid bucket. It should be one of {list(BUCKET.keys())}",
                )
            else:
                bucket_list[idx] = BUCKET[buc]
        return bucket_list

    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}


class LimitMarketOrder(BaseModel):
    openDate: int
    buy: float
    sell: float
    total: float
    delta: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1676286000, "buy": 530, "sell": 535, "total": 1065, "delta": -5}}


class LimitMarketOrderMetadata(BaseModel):
    exchanges: list[str]

    class Config:
        json_schema_extra = {"example": {"exchanges": ["binance"]}}


class LimitMarketOrderResponse(BaseModel):
    data: list[LimitMarketOrder]
    metadata: LimitMarketOrderMetadata

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1676286000, "buy": 530, "sell": 535, "total": 1065, "delta": -5}], "metadata": {"exchanges": ["binance"]}}}
