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


class FearAndGreedResponse(BaseModel):
    data: list[FearAndGreed]
