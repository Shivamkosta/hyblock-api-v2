from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.app.core.constants import exchange_mapping
from src.app.core.enums import MarketType, Normalize, TradeType
from src.app.schemas.common.base_request import BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class SlippageRequest(BaseRequestModel):
    marketTypes: MarketType = Field(Query("all", description="Please select the valid marketTypes (e.g. All, Spot, Perpetuals)."))
    tradeType: TradeType = Field(Query(default="all", description="Please select the valid tradeType (e.g. All, Buy, Sell, Delta)"))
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


class Slippage(BaseModel):
    openDate: int
    max: float
    averageMax: float
    total: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1676286000, "max": 53, "averageMax": 123, "total": -56}})


class SlippageResponse(BaseModel):
    data: list[Slippage]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1676286000, "max": 53, "averageMax": 123, "total": -56}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}})
