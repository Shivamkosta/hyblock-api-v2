from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.app.core.constants import exchange_mapping
from src.app.core.enums import Anchor, Normalize
from src.app.schemas.common.base_request import BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class WhaleRetailRequest(BaseRequestModel):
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

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class AnchoredWhaleRetailRequest(BaseRequestModel):
    exchange: str = Field(
        Query(
            default=..., description="Please enter the valid exchange, you can enter single exchange. All the supported exchanges with their respective coins can be fetched via `/catalog` endpoint."
        )
    )
    anchor: Anchor = Field(
        Query(
            default="1d",
            description='Please enter the anchor period (e.g. `"1d", "1h", "4h"`). If you do not enter any value the default will be `"1d"`.',
        )
    )

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class WhaleRetailDelta(BaseModel):
    openDate: int
    whaleRetailDelta: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1683417600, "whaleRetailDelta": 5.805907172995783}})


class WhaleRetailDeltaResponse(BaseModel):
    data: list[WhaleRetailDelta]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1683417600, "whaleRetailDelta": 5.805907172995783}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}})


class AnchoredWhaleRetailDelta(BaseModel):
    openDate: int
    cumulativeWhaleRetailDelta: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1755070200, "cumulativeWhaleRetailDelta": -0.7599999999999909}})


class AnchoredWhaleRetailDeltaResponse(BaseModel):
    data: list[AnchoredWhaleRetailDelta]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"openDate": 1755070200, "cumulativeWhaleRetailDelta": -0.7599999999999909}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}}
    )
