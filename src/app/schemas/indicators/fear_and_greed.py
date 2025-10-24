from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from src.app.core.constants import exchange_mapping
from src.app.schemas.common.base_request import AdvanceFilterWithoutAnchorModel, CommonRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class FearAndGreedRequest(AdvanceFilterWithoutAnchorModel, CommonRequestModel):
    exchange: str = Field(Query(default="bitmex", include_in_schema=False))
    coin: str = Field(Query(default="btc", include_in_schema=False))

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["bitmex"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class FearAndGreed(BaseModel):
    openDate: int
    value: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1691657100, "value": 53}})


class FearAndGreedResponse(BaseModel):
    data: list[FearAndGreed]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1691657100, "value": 53}], "metadata": {"exchanges": [exchange_mapping["bitmex"]]}}})
