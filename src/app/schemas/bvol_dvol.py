from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from src.app.schemas.common.base_request import BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class BvolDvolRequest(BaseRequestModel):
    exchange: str = Field(
        Query(
            default=..., description="Please enter the valid exchange, you can enter single exchange. All the supported exchanges with their respective coins can be fetched via `/catalog` endpoint."
        )
    )

    # class Config:
    #     json_schema_extra = {"example": {"exchange": "binancestable", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": "binancestable", "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class BvolDvol(BaseModel):
    openDate: int
    open: float
    low: float
    high: float
    close: float

    model_config = ConfigDict(
        json_schema_extra={
            "example": {"data": [{"openDate": 1695892500, "open": 39.83476124, "low": 39.88290896, "high": 39.83478107, "close": 39.88290896}], "metadata": {"exchanges": ["binancestable"]}}
        }
    )


class BvolDvolResponse(BaseModel):
    data: list[BvolDvol]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1695892500, "open": 39.83476124, "low": 39.88290896, "high": 39.83478107, "close": 39.88290896}})
