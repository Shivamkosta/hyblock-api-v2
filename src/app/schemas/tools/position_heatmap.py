from typing import Generic, Optional, TypeVar

from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from src.app.core.constants import exchange_mapping
from src.app.core.enums import GraphTypePositionHeatmap, LookbackPositionHeatmap
from src.app.schemas.common.base_request import CoinExchangeModel
from src.app.schemas.common.metadata import MetaDataExchanges

# A generic type variable for profile type
T = TypeVar("T")


# Request Schema
class BaseHeatmapToolRequest(CoinExchangeModel, Generic[T]):
    exchange: str = Field(
        Query(
            ...,
            description="Please enter the valid exchange, you can enter single exchange, All the supported exchanges with their respective coins can be fetched via `/catalog` endpoint.",
        )
    )
    lookback: LookbackPositionHeatmap = Field(Query("12_hours", description="Please select the valid lookback."))
    graphType: T = Field(Query(..., description="Please select the valid graph type."))
    timestamp: Optional[int] = Field(Query(None, description="Please enter the valid timestamp. If you do not enter any timestamp the default will be the current time (e.g. 1661236020)."))

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})


class PositionHeatmapToolRequest(BaseHeatmapToolRequest[GraphTypePositionHeatmap]):
    pass


class PositionHeatmap(BaseModel):
    # timestamp: int
    size: float
    startingPrice: float
    endingPrice: float

    model_config = ConfigDict(json_schema_extra={"example": {"timestamp": 1694433600, "size": 0, "startingPrice": 21443.6, "endingPrice": 21493.6}})


class PositionHeatmapToolResponse(BaseModel):
    data: list[PositionHeatmap]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"timestamp": 1694433600, "size": 0, "startingPrice": 21443.6, "endingPrice": 21493.6}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}}
    )
