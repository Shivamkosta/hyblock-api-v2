from pydantic import BaseModel

from src.app.schemas.common.base_request import BaseRequestModel


class BvolDvolRequest(BaseRequestModel):
    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class BvolDvol(BaseModel):
    openDate: int
    open: float
    low: float
    high: float
    close: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1695892500, "open": 39.83476124, "low": 39.88290896, "high": 39.83478107, "close": 39.88290896}}


class BvolDvolMetadata(BaseModel):
    exchanges: list[str]

    class Config:
        json_schema_extra = {"example": {"exchanges": ["binance"]}}


class BvolDvolResponse(BaseModel):
    data: list[BvolDvol]
    metadata: BvolDvolMetadata

    class Config:
        json_schema_extra = {
            "example": {"data": [{"openDate": 1695892500, "open": 39.83476124, "low": 39.88290896, "high": 39.83478107, "close": 39.88290896}], "metadata": {"exchanges": ["binance"]}}
        }
