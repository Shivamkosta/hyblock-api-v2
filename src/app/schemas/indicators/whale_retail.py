from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from src.app.core.constants import exchange_mapping
from src.app.core.enums import Anchor
from src.app.schemas.common.base_request import AdvanceFilterModel, BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class WhaleRetailRequest(AdvanceFilterModel, BaseRequestModel):
    exchange: str = Field(
        Query(
            default=..., description="Please enter the valid exchange, you can enter single exchange. All the supported exchanges with their respective coins can be fetched via `/catalog` endpoint."
        )
    )

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class AnchoredWhaleRetailRequest(BaseRequestModel):
    exchange: str = Field(
        Query(
            default=..., description="Please enter the valid exchange, you can enter single exchange. All the supported exchanges with their respective coins can be fetched via `/catalog` endpoint."
        )
    )
    anchor: Anchor = Field(
        Query(
            default=Anchor.ONE_DAY.value,
            description='Please select the valid anchor period, If you do not select any value the default will be `"1d"`. <br> `1h`: `1 hour` <br> `4h`: `4 hours` <br> `1d`: `1 day`',
        )
    )

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class WhaleRetailDelta(BaseModel):
    openDate: int
    whaleRetailDelta: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1683417600, "whaleRetailDelta": 5.805907172995783}})


class WhaleRetailDeltaResponse(BaseModel):
    data: list[WhaleRetailDelta]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1683417600, "whaleRetailDelta": 5.805907172995783}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}})


class AnchoredWhaleRetailDelta(BaseModel):
    openDate: int
    cumulativeWhaleRetailDelta: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1755070200, "cumulativeWhaleRetailDelta": -0.7599999999999909}})


class AnchoredWhaleRetailDeltaResponse(BaseModel):
    data: list[AnchoredWhaleRetailDelta]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"openDate": 1755070200, "cumulativeWhaleRetailDelta": -0.7599999999999909}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}}
    )
