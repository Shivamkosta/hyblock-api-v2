from typing import Generic, Optional, TypeVar

from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from src.app.core.constants import exchange_mapping
from src.app.core.enums import LookbackOiProfile, Precision, ProfilesType
from src.app.schemas.common.base_request import CoinExchangeModel

# A generic type variable for profile type
T = TypeVar("T")


# Request Schema
class BaseProfileRequest(CoinExchangeModel, Generic[T]):
    exchange: str = Field(
        Query(
            ...,
            description="Please enter the valid exchange, you can enter single exchange, All the supported exchanges with their respective coins can be fetched via `/catalog` endpoint.",
        )
    )
    lookback: LookbackOiProfile = Field(
        Query(
            "1d",
            description="Please select the valid lookback, <br> The difference between 30d and m (This Month) is that 30d represents a rolling 30-day period, while m refers to the current calendar month. For example, if today is August 26, 2025, 30d covers the period from July 27, 2025, to August 26, 2025, whereas m refers to the period starting August 1, 2025. <br>\
              `d`: `Today | 5 min timeframe`, <br>\
              `w`: `This Week | 5 min timeframe`, <br>\
              `m`: `This Month | 5 min timeframe`, <br>\
              `qtr`: `This Quarter | 15 min timeframe`, <br>\
              `y`: `This Year | 1h timeframe`, <br>\
              `1d`: `1 Day | 5 min timeframe`, <br>\
              `7d`: `7 Days | 5 min timeframe`, <br>\
              `30d`: `30 Days | 5 min timeframe`, <br>\
              `90d`: `90 Days | 15 min timeframe`, <br>\
              `365d`: `365 Days |1h timeframe`",
        )
    )
    profileType: T = Field(Query(..., description="Please select the valid profile type."))
    precision: Precision = Field(Query("2", description="Please select the precision."))

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "exchange": exchange_mapping["binance"],
                "coin": "BTC",
                "timeframe": "1m",
                "limit": 50,
            }
        }
    )


class ProfilesToolRequest(BaseProfileRequest[ProfilesType]):
    pass


class ProfileTool(BaseModel):
    price: float
    size: Optional[float]
    size1: Optional[float] = None  # Added conditional field

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "price": 108940.6,
                "size": 1524800,
                "size1": 1320000,  # Example value shown for applicable profile types
            }
        }
    )


class ProfileMetadata(BaseModel):
    exchanges: list[str]

    model_config = ConfigDict(json_schema_extra={"example": {"exchanges": [exchange_mapping["binance"]]}})


class ProfileToolResponse(BaseModel):
    currentPrice: float
    startDate: int
    endDate: int
    data: list[ProfileTool]
    metadata: ProfileMetadata

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "currentPrice": 118437.7,
                "startDate": 1752105600,
                "endDate": 1752227640,
                "data": [{"price": 108940.6, "size": 1524800, "size1": 1320000}],
                "metadata": {"exchanges": [exchange_mapping["binance"]]},
            }
        }
    )


class ProfileToolResponseWrapper(BaseModel):
    data: ProfileToolResponse

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "data": {
                    "currentPrice": 118437.7,
                    "startDate": 1752105600,
                    "endDate": 1752227640,
                    "data": [{"price": 107514.9, "size": 1524800, "size1": 1300000}],
                    "metadata": {"exchanges": [exchange_mapping["binance"]]},
                }
            }
        }
    )
