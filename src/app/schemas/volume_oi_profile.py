from fastapi import Query
from pydantic import BaseModel, Field

from src.app.core.enums import Lookback_Oi_Profile, Precision, ProfileType_OI, ProfileType_Volume
from src.app.schemas.common.base_request import CoinExchangeModel
from src.app.schemas.common.metadata import MetaDataExchanges


class OIProfileRequest(CoinExchangeModel):
    exchange: str = Field(
        Query(
            ...,
            description="Please enter the valid exchange, you can enter single exchange, All the supported exchanges with their respective coins can be fetched via `/catalog` endpoint.",
        )
    )
    coin: str = Field(
        Query(
            ...,
            description="Please enter the valid coin. All the supported coins with their respective exchanges can be fetched via `/catalog` endpoint.",
        )
    )
    lookback: Lookback_Oi_Profile = Field(Query("d", description="Please select the valid lookback."))
    profileType: ProfileType_OI = Field(Query(..., description="Please select the valid profile type."))
    precision: Precision = Field(Query("0", description="Please select the precision."))

    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class VolumeProfileRequest(BaseModel):
    exchange: str = Field(
        Query(
            ...,
            description="<small>Please enter the valid exchange, you can enter single exchange, All the supported exchanges with their respective coins can be fetched via “/catalog” endpoint.</small>",
        )
    )
    coin: str = Field(
        Query(
            ...,
            description="Please enter the valid coin. All the supported coins with their respective exchanges can be fetched via “/catalog” endpoint.",
        )
    )
    lookback: Lookback_Oi_Profile = Field(Query("d", description="Please select the valid lookback."))
    profileType: ProfileType_Volume = Field(Query(..., description="Please select the valid profile type."))
    precision: Precision = Field(Query("0", description="Please select the precision."))

    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class VolumeOIProfile(BaseModel):
    startDate: int
    endDate: int
    currentPrice: float
    price: float
    size: float

    class Config:
        json_schema_extra = {"example": {"startDate": 1678755600, "endDate": 1678842000, "currentPrice": 0.4039, "price": 0.3978, "size": -304510.68803635985}}


class VolumeOIProfileResponse(BaseModel):
    data: list[VolumeOIProfile]
    metadata: MetaDataExchanges

    class Config:
        json_schema_extra = {
            "example": {"data": [{"startDate": 1678755600, "endDate": 1678842000, "currentPrice": 0.4039, "price": 0.3978, "size": -304510.68803635985}], "metadata": {"exchanges": ["binance"]}}
        }
