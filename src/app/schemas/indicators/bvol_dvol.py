from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from src.app.core.constants import exchange_mapping
from src.app.schemas.common.base_request import AdvanceFilterWithoutAnchorModel, BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class BvolDvolRequest(AdvanceFilterWithoutAnchorModel, BaseRequestModel):
    exchange: str = Field(
        Query(
            default=..., description="Please enter the valid exchange, you can enter single exchange. All the supported exchanges with their respective coins can be fetched via `/catalog` endpoint."
        )
    )

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class BvolDvol(BaseModel):
    openDate: int
    open: float
    low: float
    high: float
    close: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1695892500, "open": 39.83476124, "low": 39.88290896, "high": 39.83478107, "close": 39.88290896}})


class BvolResponse(BaseModel):
    data: list[BvolDvol]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "data": [{"openDate": 1695892500, "open": 39.83476124, "low": 39.88290896, "high": 39.83478107, "close": 39.88290896}],
                "metadata": {"exchanges": [exchange_mapping["binance"]]},
            }
        }
    )


class DvolResponse(BaseModel):
    data: list[BvolDvol]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "data": [{"openDate": 1695892500, "open": 39.83476124, "low": 39.88290896, "high": 39.83478107, "close": 39.88290896}],
                "metadata": {"exchanges": [exchange_mapping["deribit"]]},
            }
        }
    )
