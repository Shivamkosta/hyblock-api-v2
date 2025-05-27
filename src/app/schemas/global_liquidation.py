from fastapi import Query
from pydantic import BaseModel, Field, field_validator

from src.app.core.constants import BUCKET
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.schemas.common.base_request import BaseRequestModel


class GlobalLiquidationRequest(BaseRequestModel):
    bucket: str = Field(
        Query(
            "all",
            description="You can enter one or multiple buckets with comma separated, you can add the buckets. so if user types in 1,2,3 it will do 1+2+3 as a sum.",
        )
    )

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


class GlobalLiquidation(BaseModel):
    openDate: int
    longLiquidation: float
    shortLiquidation: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1665047820, "longLiquidation": 32050, "shortLiquidation": 40}}


class GlobalLiquidationMetadata(BaseModel):
    exchanges: list[str]

    class Config:
        json_schema_extra = {"example": {"exchanges": ["binance"]}}


class GlobalLiquidationResponse(BaseModel):
    data: list[GlobalLiquidation]
    metadata: GlobalLiquidationMetadata

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1665047820, "longLiquidation": 32050, "shortLiquidation": 40}], "metadata": {"exchanges": ["binance"]}}}
