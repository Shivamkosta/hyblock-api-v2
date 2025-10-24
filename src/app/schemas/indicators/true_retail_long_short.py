from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from src.app.core.constants import exchange_mapping
from src.app.schemas.common.base_request import AdvanceFilterWithoutAnchorModel, BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class TrueRetailLongShortRequest(AdvanceFilterWithoutAnchorModel, BaseRequestModel):
    exchange: str = Field(
        Query(
            default=..., description="Please enter the valid exchange, you can enter single exchange. All the supported exchanges with their respective coins can be fetched via `/catalog` endpoint."
        )
    )

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})


class TrueRetailLongShort(BaseModel):
    openDate: int
    longPct: float
    shortPct: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1724315400, "longPct": 54.99499999999999, "shortPct": 45.00500000000001}})


class TrueRetailLongShortResponse(BaseModel):
    data: list[TrueRetailLongShort]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"openDate": 1724315400, "longPct": 54.99499999999999, "shortPct": 45.00500000000001}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}}
    )
