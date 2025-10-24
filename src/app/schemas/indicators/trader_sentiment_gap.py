from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from src.app.core.constants import exchange_mapping
from src.app.schemas.common.base_request import AdvanceFilterWithoutAnchorModel, BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class TraderSentimentGapRequest(AdvanceFilterWithoutAnchorModel, BaseRequestModel):
    exchange: str = Field(
        Query(
            default=..., description="Please enter the valid exchange, you can enter single exchange. All the supported exchanges with their respective coins can be fetched via `/catalog` endpoint."
        )
    )

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})


class TraderSentimentGap(BaseModel):
    openDate: int
    traderSentimentGap: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1736161800, "traderSentimentGap": 4.175000000000004}})


class TraderSentimentGapResponse(BaseModel):
    data: list[TraderSentimentGap]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1736161800, "traderSentimentGap": 4.175000000000004}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}})
