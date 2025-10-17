from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from src.app.core.constants import exchange_mapping
from src.app.core.enums import MarketType
from src.app.schemas.common.base_request import AdvanceFilterWithoutAnchorModel, BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class BotTrackerRequest(AdvanceFilterWithoutAnchorModel, BaseRequestModel):
    marketTypes: MarketType = Field(Query(MarketType.ALL.value, description='Please select the valid marketTypes (e.g. "all", "spot", "perpetuals").'))

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class BotTracker(BaseModel):
    openDate: int
    total: float
    buy: float
    sell: float
    delta: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1691658180, "total": 3, "buy": 3, "sell": 0, "delta": 3}})


class BotTrackerResponse(BaseModel):
    data: list[BotTracker]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"openDate": 1748236500, "total": 3, "buy": 3, "sell": 0, "delta": 3}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}}
    )
