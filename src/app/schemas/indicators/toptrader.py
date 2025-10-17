from typing import Optional

from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from src.app.core.constants import exchange_mapping
from src.app.core.enums import Anchor
from src.app.schemas.common.base_request import AdvanceFilterModel, BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class TTRequest(AdvanceFilterModel, BaseRequestModel):
    exchange: str = Field(
        Query(
            default=..., description="Please enter the valid exchange, you can enter single exchange. All the supported exchanges with their respective coins can be fetched via `/catalog` endpoint."
        )
    )
    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})


class AnchoredTopTraderRequest(BaseRequestModel):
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


class TopTrader(BaseModel):
    openDate: int
    longPct: float
    shortPct: float
    lsRatio: Optional[float] = None

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1665047820, "longPct": 56.599999999999994, "shortPct": 43.4, "lsRatio": 1.304147465437788}})


class TopTraderAccountsResponse(BaseModel):
    data: list[TopTrader]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={
            "example": {"data": [{"openDate": 1665047820, "longPct": 56.599999999999994, "shortPct": 43.4, "lsRatio": 1.304147465437788}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}
        }
    )


class TopTraderPositionsResponse(BaseModel):
    data: list[TopTrader]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={
            "example": {"data": [{"openDate": 1665047820, "longPct": 56.599999999999994, "shortPct": 43.4, "lsRatio": 1.304147465437788}], "metadata": {"exchanges": [exchange_mapping["binance"]]}}
        }
    )


class AnchoredTopTraderAccountsPositions(BaseModel):
    openDate: int
    cumulativeLongPct: float
    cumulativeShortPct: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1755069000, "cumulativeLongPct": 2.8700000000000045, "cumulativeShortPct": -2.86999999999999030}})


class AnchoredTopTraderAccountsResponse(BaseModel):
    data: list[AnchoredTopTraderAccountsPositions]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "data": [{"openDate": 1755069000, "cumulativeLongPct": 2.8700000000000045, "cumulativeShortPct": -2.86999999999999030}],
                "metadata": {"exchanges": [exchange_mapping["binance"]]},
            }
        }
    )


class AnchoredTopTraderPositionsResponse(BaseModel):
    data: list[AnchoredTopTraderAccountsPositions]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "data": [{"openDate": 1755069000, "cumulativeLongPct": 2.8700000000000045, "cumulativeShortPct": -2.86999999999999030}],
                "metadata": {"exchanges": [exchange_mapping["binance"]]},
            }
        }
    )
