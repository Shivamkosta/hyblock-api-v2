from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.app.core.constants import exchange_mapping
from src.app.core.enums import Anchor, Normalize
from src.app.schemas.common.base_request import BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class GlobalAccountRequest(BaseRequestModel):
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


class AnchoredGlobalAccountsRequest(BaseRequestModel):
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


class GlobalAccounts(BaseModel):
    openDate: int
    longPct: float
    shortPct: float
    lsRatio: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1691657100, "longPct": 54.87, "shortPct": 45.129, "lsRatio": 1.2158}})


class GlobalAccountsResponse(BaseModel):
    data: list[GlobalAccounts]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"openDate": 1691657100, "longPct": 54.87, "shortPct": 45.129, "lsRatio": 1.2158}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}}
    )


class AnchoredGlobalAccounts(BaseModel):
    openDate: int
    cumulativeLongPct: float
    cumulativeShortPct: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1755070200, "cumulativeLongPct": 1.0900000000000034, "cumulativeShortPct": -1.0899999999999963}})


class AnchoredGlobalAccountsResponse(BaseModel):
    data: list[AnchoredGlobalAccounts]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "data": [{"openDate": 1755070200, "cumulativeLongPct": 1.0900000000000034, "cumulativeShortPct": -1.0899999999999963}],
                "metadata": {"exchanges": [exchange_mapping["binance"]]},
            }
        }
    )
