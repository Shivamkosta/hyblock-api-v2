from typing import Generic, Optional, TypeVar

from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from src.app.core.constants import exchange_mapping
from src.app.core.enums import GraphTypePositionHeatmap, Lookback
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
    lookback: Lookback = Field(
        Query(
            Lookback.TWELVE_HOUR.value,
            description="Please select the valid lookback: <br> `12h`: `12 hours | 1 Min timeframe` <br> `1d`: `1 day | 5 Min timeframe` <br> `3d`: `3 days | 5 Min timeframe` <br> `7d`: `7 days | 5 Min timeframe` <br> `1m`: `1 Month | 15 Min timeframe` <br> `3m`: `3 Months | 1 Hr timeframe` <br> `6m`: `6 Months | 4 Hrs timeframe` <br> `1y`: `1 year | 1 Day timeframe` <br> `2y`: `2 years | 1 Day timeframe`",
        )
    )
    graphType: T = Field(Query(..., description="Please select the valid graph type."))
    timestamp: Optional[int] = Field(Query(None, description="Please enter the valid timestamp. If you do not enter any timestamp the default will be the current time (e.g. 1751328000)."))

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
