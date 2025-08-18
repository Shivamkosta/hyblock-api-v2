from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.app.core.constants import exchange_mapping
from src.app.core.enums import Normalize
from src.app.schemas.common.base_request import BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges

min_depth = 1


class PreviousLevelRequest(BaseRequestModel):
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


class PreviousDayLevel(BaseModel):
    openDate: int
    pdOpen: float
    pdHigh: float
    pdLow: float
    pdEq: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1691366700, "pdOpen": 29075.9, "pdHigh": 29274.5, "pdLow": 28682.3, "pdEq": 28978.4}})


class PreviousDayLevelResponse(BaseModel):
    data: list[PreviousDayLevel]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={
            "example": {"data": [{"openDate": 1691366700, "pdOpen": 29075.9, "pdHigh": 29274.5, "pdLow": 28682.3, "pdEq": 28978.4}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}
        }
    )


class PreviousMonthLevel(BaseModel):
    openDate: int
    pdOpen: float
    pdHigh: float
    pdLow: float
    pdEq: float
    closeDate: int

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1749513600, "pmOpen": 29075.9, "pmHigh": 29274.5, "pmLow": 28682.3, "pmEq": 28978.4, "closeDate": 1750032000}})


class PreviousMonthLevelResponse(BaseModel):
    data: list[PreviousMonthLevel]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "data": [{"openDate": 1749513600, "pmOpen": 29075.9, "pmHigh": 29274.5, "pmLow": 28682.3, "pmEq": 28978.4, "closeDate": 1750032000}],
                "metadata": {"exchanges": [exchange_mapping["binance"]]},
            }
        }
    )


class PreviousWeekLevel(BaseModel):
    openDate: int
    pdOpen: float
    pdHigh: float
    pdLow: float
    pdEq: float
    closeDate: int

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1749513600, "pwOpen": 29075.9, "pwHigh": 29274.5, "pwLow": 28682.3, "pwEq": 28978.4, "closeDate": 1750032000}})


class PreviousWeekLevelResponse(BaseModel):
    data: list[PreviousWeekLevel]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "data": [{"openDate": 1749513600, "pwOpen": 29075.9, "pwHigh": 29274.5, "pwLow": 28682.3, "pwEq": 28978.4, "closeDate": 1750032000}],
                "metadata": {"exchanges": [exchange_mapping["binance"]]},
            }
        }
    )
