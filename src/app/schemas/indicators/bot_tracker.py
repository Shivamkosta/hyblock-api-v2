from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.app.core.constants import exchange_mapping
from src.app.core.enums import MarketType, Normalize
from src.app.schemas.common.base_request import BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class BotTrackerRequest(BaseRequestModel):
    marketTypes: MarketType = Field(Query("all", description="Please select the valid marketTypes (e.g. All, Spot, Perpetuals)."))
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


class BotTracker(BaseModel):
    openDate: int
    total: float
    buy: float
    sell: float
    delta: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1691658180, "total": 3, "buy": 3, "sell": 0, "delta": 3}})


class BotTrackerResponse(BaseModel):
    data: list[BotTracker]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"openDate": 1748236500, "total": 3, "buy": 3, "sell": 0, "delta": 3}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}}
    )
