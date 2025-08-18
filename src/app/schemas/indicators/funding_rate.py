from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.app.core.constants import exchange_mapping
from src.app.core.enums import AggregationType, Normalize
from src.app.schemas.common.base_request import BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class FundingRateRequest(BaseRequestModel):
    aggregationType: AggregationType = Field(
        Query(
            "sum",
            description="Please select the aggregationType By Default Sum (e.g. Sum,Average).",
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

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class FundingRate(BaseModel):
    openDate: int
    fundingRate: float
    indicativeFundingRate: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1665047820, "fundingRate": 0.0001436, "indicativeFundingRate": 0.0007355}})


class FundingRateResponse(BaseModel):
    data: list[FundingRate]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"openDate": 1665047820, "fundingRate": 0.0001436, "indicativeFundingRate": 0.0007355}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}}
    )
