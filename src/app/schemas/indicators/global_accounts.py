from typing import Optional

from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from src.app.core.constants import exchange_mapping
from src.app.core.enums import Anchor
from src.app.schemas.common.base_request import AdvanceFilterModel, BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class GlobalAccountRequest(AdvanceFilterModel, BaseRequestModel):
    exchange: str = Field(
        Query(
            default=..., description="Please enter the valid exchange, you can enter single exchange. All the supported exchanges with their respective coins can be fetched via `/catalog` endpoint."
        )
    )
    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class AnchoredGlobalAccountsRequest(BaseRequestModel):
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


class GlobalAccounts(BaseModel):
    openDate: int
    longPct: float
    shortPct: float
    lsRatio: Optional[float] = None

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1691657100, "longPct": 54.87, "shortPct": 45.129, "lsRatio": 1.2158}})


class GlobalAccountsResponse(BaseModel):
    data: list[GlobalAccounts]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"openDate": 1691657100, "longPct": 54.87, "shortPct": 45.129, "lsRatio": 1.2158}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}}
    )


class AnchoredGlobalAccounts(BaseModel):
    openDate: int
    cumulativeLongPct: float
    cumulativeShortPct: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1755070200, "cumulativeLongPct": 1.0900000000000034, "cumulativeShortPct": -1.0899999999999963}})


class AnchoredGlobalAccountsResponse(BaseModel):
    data: list[AnchoredGlobalAccounts]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "data": [{"openDate": 1755070200, "cumulativeLongPct": 1.0900000000000034, "cumulativeShortPct": -1.0899999999999963}],
                "metadata": {"exchanges": [exchange_mapping["binance"]]},
            }
        }
    )
