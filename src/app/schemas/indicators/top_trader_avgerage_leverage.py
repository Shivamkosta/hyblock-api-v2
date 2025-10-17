from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from src.app.core.constants import exchange_mapping
from src.app.schemas.common.base_request import AdvanceFilterWithoutAnchorModel, BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class TopTraderAverageLeverageRequest(AdvanceFilterWithoutAnchorModel, BaseRequestModel):
    exchange: str = Field(
        Query(
            ...,
            description="Please enter the valid exchange, you can enter single exchange. All the supported exchanges with their respective coins can be fetched via `/catalog` endpoint.",
        )
    )

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["okx"], "coin": "BTC", "timeframe": "1m", "limit": 50}})


class TopTraderAverageLeverageUsed(BaseModel):
    openDate: int
    avgLongLev: float
    avgShortLev: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1665047820, "avgLongLev": 8.591, "avgShortLev": 10.07}})


class TopTraderAverageLeverageUsedResponse(BaseModel):
    data: list[TopTraderAverageLeverageUsed]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1665047820, "avgLongLev": 8.591, "avgShortLev": 10.07}], "metadata": {"exchanges": [exchange_mapping["okx"]]}}})


class TopTraderAverageLeverageDelta(BaseModel):
    openDate: int
    avgLevDelta: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1665047820, "avgLevDelta": -1.479}})


class TopTraderAverageLeverageDeltaResponse(BaseModel):
    data: list[TopTraderAverageLeverageDelta]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1665047820, "avgLevDelta": -1.479}], "metadata": {"exchanges": [exchange_mapping["okx"]]}}})
