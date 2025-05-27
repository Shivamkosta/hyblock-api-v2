from pydantic import BaseModel

from src.app.schemas.common.base_request import BaseRequestModel


class FearAndGreedRequest(BaseRequestModel):
    class Config:
        json_schema_extra = {"example": {"exchange": "bitmex", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class FearAndGreed(BaseModel):
    openDate: int
    value: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1691657100, "value": 53}}


class FearAndGreedMetadata(BaseModel):
    exchanges: list[str]

    class Config:
        json_schema_extra = {"example": {"exchanges": ["binance"]}}


class FearAndGreedResponse(BaseModel):
    data: list[FearAndGreed]
    metadata: FearAndGreedMetadata

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1691657100, "value": 53}], "metadata": {"exchanges": ["binance"]}}}
