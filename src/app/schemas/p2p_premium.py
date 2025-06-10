from fastapi import Query
from pydantic import BaseModel, Field

from src.app.schemas.common.base_request import CommonRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class PremiumP2PRequest(CommonRequestModel):
    exchange: str = Field(Query(default="okx", include_in_schema=False))
    coin: str = Field(Query(default="btc", include_in_schema=False))

    class Config:
        json_schema_extra = {"example": {"exchange": "okx", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class PremiumP2P(BaseModel):
    openDate: int
    usdcPremium: float
    usdtPremium: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1691987220, "usdcPremium": 100.95, "usdtPremium": 100.6}}


class PremiumP2PResponse(BaseModel):
    data: list[PremiumP2P]
    metadata: MetaDataExchanges

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1691987220, "usdcPremium": 100.95, "usdtPremium": 100.6}], "metadata": {"exchanges": ["binancestable"]}}}
