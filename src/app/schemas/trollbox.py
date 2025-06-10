from fastapi import Query
from pydantic import BaseModel, Field

from src.app.schemas.common.base_request import CommonRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class TrollBoxRequest(CommonRequestModel):
    exchange: str = Field(Query(default="bitmex", include_in_schema=False))
    coin: str = Field(Query(default="btc", include_in_schema=False))
    user: str = Field(
        Query(
            "all",
            description="You can enter trollbox user, By default: all",
        )
    )

    class Config:
        json_schema_extra = {"example": {"exchange": "bitmex", "timeframe": "1m", "limit": 50}}


class TrollBox(BaseModel):
    openDate: int
    long: float
    short: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1665047820, "long": 30000, "short": -50000}}


class TrollBoxResponse(BaseModel):
    data: list[TrollBox]
    metadata: MetaDataExchanges

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1665047820, "long": 30000, "short": -50000}], "metadata": {"exchanges": ["binancestable"]}}}
