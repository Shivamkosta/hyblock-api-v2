from fastapi import Query
from pydantic import BaseModel, Field

from src.app.schemas.common.base_request import CommonRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class FearAndGreedRequest(CommonRequestModel):
    exchange: str = Field(Query(default="bitmex", include_in_schema=False))
    coin: str = Field(Query(default="btc", include_in_schema=False))

    class Config:
        json_schema_extra = {"example": {"exchange": "bitmex", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class FearAndGreed(BaseModel):
    openDate: int
    value: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1691657100, "value": 53}}


class FearAndGreedResponse(BaseModel):
    data: list[FearAndGreed]
    metadata: MetaDataExchanges

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1691657100, "value": 53}], "metadata": {"exchanges": ["binancestable"]}}}
