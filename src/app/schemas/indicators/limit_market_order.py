from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.app.core.constants import BUCKET, exchange_mapping
from src.app.core.enums import MarketType
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.schemas.common.base_request import BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges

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

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})


class LimitMarketOrder(BaseModel):
    openDate: int
    buy: float
    sell: float
    total: float
    delta: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1676286000, "buy": 530, "sell": 535, "total": 1065, "delta": -5}})


class LimitMarketOrderResponse(BaseModel):
    data: list[LimitMarketOrder]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"openDate": 1676286000, "buy": 530, "sell": 535, "total": 1065, "delta": -5}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}}
    )
