from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from src.app.core.constants import exchange_mapping
from src.app.core.enums import MarketType, TradeType
from src.app.schemas.common.base_request import BaseRequestModel, NormalizeModel
from src.app.schemas.common.metadata import MetaDataExchanges


class SlippageRequest(NormalizeModel, BaseRequestModel):
    marketTypes: MarketType = Field(Query("all", description="Please select the valid marketTypes (e.g. All, Spot, Perpetuals)."))
    tradeType: TradeType = Field(Query(default="all", description="Please select the valid tradeType (e.g. All, Buy, Sell, Delta)"))

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class Slippage(BaseModel):
    openDate: int
    max: float
    averageMax: float
    total: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1676286000, "max": 53, "averageMax": 123, "total": -56}})


class SlippageResponse(BaseModel):
    data: list[Slippage]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1676286000, "max": 53, "averageMax": 123, "total": -56}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}})
