from pydantic import BaseModel

from src.app.schemas.common.base_request import BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class UserBotRatioRequest(BaseRequestModel):
    class Config:
        json_schema_extra = {"example": {"exchange": "bitmex", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class UserBotRatio(BaseModel):
    openDate: int
    users: float
    bots: float
    ubRatio: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1692180900, "users": 1916, "bots": 78022, "ubRatio": 0.9760314243538742}}


class UserBotRatioResponse(BaseModel):
    data: list[UserBotRatio]
    metadata: MetaDataExchanges

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1692180900, "users": 1916, "bots": 78022, "ubRatio": 0.9760314243538742}], "metadata": {"exchanges": ["binance"]}}}
