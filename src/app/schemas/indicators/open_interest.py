from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.app.core.constants import exchange_mapping
from src.app.core.enums import Anchor, Normalize
from src.app.schemas.common.base_request import BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class OpenInterestRequest(BaseRequestModel):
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

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class AnchoredOIDeltaRequest(BaseRequestModel):
    anchor: Anchor = Field(
        Query(
            default="1d",
            description='Please enter the anchor period (e.g. `"1d", "1h", "4h"`). If you do not enter any value the default will be `"1d"`.',
        )
    )

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})


class OpenInterest(BaseModel):
    openDate: int
    open: float
    low: float
    high: float
    close: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1665047820, "open": 3298101915.6755, "low": 3297517559.4792995, "high": 3297517559.4792995, "close": 3297517559.4792995}})


class OpenInterestResponse(BaseModel):
    data: list[OpenInterest]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "data": [{"openDate": 1665047820, "open": 3298101915.6755, "low": 3297517559.4792995, "high": 3297517559.4792995, "close": 3297517559.4792995}],
                "metadata": {"exchanges": [exchange_mapping["binance"]]},
            }
        }
    )


class OpenInterestDelta(BaseModel):
    openDate: int
    openInterestDelta: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1665047820, "openInterestDelta": -390976.8887000084}})


class OpenInterestDeltaResponse(BaseModel):
    data: list[OpenInterestDelta]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1665047820, "openInterestDelta": -390976.8887000084}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}})


class AnchoredOIDelta(BaseModel):
    openDate: int
    cumulativeOIDelta: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1731110400, "cumulativeOIDelta": -174231946.92699814}})


class AnchoredOIDeltaResponse(BaseModel):
    data: list[AnchoredOIDelta]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1731110400, "cumulativeOIDelta": -174231946.92699814}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}})
