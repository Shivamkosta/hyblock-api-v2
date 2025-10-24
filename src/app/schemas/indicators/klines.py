from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from src.app.core.constants import exchange_mapping
from src.app.schemas.common.base_request import AdvanceFilterWithoutAnchorModel, BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class KlinesRequest(AdvanceFilterWithoutAnchorModel, BaseRequestModel):
    exchange: str = Field(
        Query(
            default=..., description="Please enter the valid exchange, you can enter single exchange. All the supported exchanges with their respective coins can be fetched via `/catalog` endpoint."
        )
    )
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
