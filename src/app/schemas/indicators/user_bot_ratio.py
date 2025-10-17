from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from src.app.core.constants import exchange_mapping
from src.app.schemas.common.base_request import AdvanceFilterWithoutAnchorModel, CommonRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class UserBotRatioRequest(AdvanceFilterWithoutAnchorModel, CommonRequestModel):
    exchange: str = Field(Query(default="bitmex", include_in_schema=False))
    coin: str = Field(Query(default="btc", include_in_schema=False))

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["bitmex"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class UserBotRatio(BaseModel):
    openDate: int
    users: float
    bots: float
    ubRatio: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1692180900, "users": 1916, "bots": 78022, "ubRatio": 0.9760314243538742}})


class UserBotRatioResponse(BaseModel):
    data: list[UserBotRatio]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"openDate": 1692180900, "users": 1916, "bots": 78022, "ubRatio": 0.9760314243538742}], "metadata": {"exchanges": [exchange_mapping["bitmex"]]}}}
    )
