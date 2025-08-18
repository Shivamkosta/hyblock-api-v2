from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.app.core.constants import exchange_mapping
from src.app.core.enums import Normalize
from src.app.schemas.common.base_request import BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class KlinesRequest(BaseRequestModel):
    exchange: str = Field(
        Query(
            default=..., description="Please enter the valid exchange, you can enter single exchange. All the supported exchanges with their respective coins can be fetched via `/catalog` endpoint."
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

    model_config = ConfigDict(json_schema_extra={"example": {"coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class Klines(BaseModel):
    openDate: int
    open: float
    close: float
    high: float
    low: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1692344580, "open": 56.31, "close": 56.27, "high": 56.32, "low": 56.27}})


class KlinesResponse(BaseModel):
    data: list[Klines]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"openDate": 1692344580, "open": 56.31, "close": 56.27, "high": 56.32, "low": 56.27}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}}
    )
