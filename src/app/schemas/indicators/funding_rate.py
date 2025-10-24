from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from src.app.core.constants import exchange_mapping
from src.app.core.enums import AggregationType, MaketTypePerpStable
from src.app.schemas.common.base_request import AdvanceFilterWithoutAnchorModel, BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class FundingRateRequest(AdvanceFilterWithoutAnchorModel, BaseRequestModel):
    marketTypes: MaketTypePerpStable = Field(Query(MaketTypePerpStable.ALL.value, description='Please select the valid marketTypes (e.g. "all", "perp_stable", "perp_coin").'))
    aggregationType: AggregationType = Field(
        Query(
            "sum",
            description='Please select the aggregationType, By Default: "sum" (e.g. "sum", "average" ).',
        )
    )

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class FundingRate(BaseModel):
    openDate: int
    fundingRate: float
    indicativeFundingRate: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1665047820, "fundingRate": 0.0001436, "indicativeFundingRate": 0.0007355}})


class FundingRateResponse(BaseModel):
    data: list[FundingRate]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"openDate": 1665047820, "fundingRate": 0.0001436, "indicativeFundingRate": 0.0007355}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}}
    )
