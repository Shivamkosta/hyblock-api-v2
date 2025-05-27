from pydantic import BaseModel

from src.app.schemas.common.base_request import BaseRequestModel


class TrueRetailLongShortRequest(BaseRequestModel):
    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}


class TrueRetailLongShort(BaseModel):
    openDate: int
    longPct: float
    shortPct: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1724315400, "longPct": 54.99499999999999, "shortPct": 45.00500000000001}}


class TrueRetailLongShortMetadata(BaseModel):
    exchanges: list[str]

    class Config:
        json_schema_extra = {"example": {"exchanges": ["binance"]}}


class TrueRetailLongShortResponse(BaseModel):
    data: list[TrueRetailLongShort]
    metadata: TrueRetailLongShortMetadata

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1724315400, "longPct": 54.99499999999999, "shortPct": 45.00500000000001}], "metadata": {"exchanges": ["binance"]}}}
