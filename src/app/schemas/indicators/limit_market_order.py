from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.app.core.constants import BUCKET, exchange_mapping
from src.app.core.enums import BucketSize, MarketType, Normalize
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.schemas.common.base_request import BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges

min_depth = 1


class LimitMarketOrderRequest(BaseRequestModel):
    marketTypes: MarketType = Field(Query("all", description="Please select the valid marketTypes (e.g. All, Spot, Perpetuals)."))
    bucket: BucketSize = Field(
        Query(
            "all",
            description="You can enter one or multiple bucket numbers `(1-7)` separated by commas to aggregate specific size ranges. Bucket mapping: `1='0To100'`, `2='100To1k'`, `3='1kTo10k'`, `4='10kTo100k'`, `5='100kTo1M'`, `6='1MTo10M'`, `7='10MPlus'`. Examples: `'1'` for `0-100` range only, `'1,2,3'` to sum the first three buckets `(0-100 + 100-1k + 1k-10k)`, `'2,5'` to aggregate `100-1k` and `100k-1M` ranges. Use `'all'` for complete aggregation of all buckets (equivalent to `'1,2,3,4,5,6,7'`).",
        )
    )
    normalize: Normalize = Field(
        Query(
            Normalize.FALSE.value,
            description="Controls normalization of the indicator value.\n\n"
            "- `true`: Normalize using the coin's own historical min/max with the formula `(value - min) / (max - min)`.\n"
            "- `false`: Use the precomputed market-level value of the indicator without applying any normalization.\n",
        )
    )

    @field_validator("normalize")
    def normalize_fields(cls, values):
        values["coin"] = values.get("coin", "").lower()
        values["exchange"] = values.get("exchange", "").lower()
        return values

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
