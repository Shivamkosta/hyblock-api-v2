from fastapi import Query
from pydantic import BaseModel

from src.app.core.enums import Lookback_Oi_Profile, Precision, ProfileType_OI, ProfileType_Volume


class OIProfileRequest(BaseModel):
    exchange: str = Query(
        ...,
        description="<small>Please enter the valid exchange, you can enter single exchange, All the supported exchanges with their respective coins can be fetched via “/catalog” endpoint.</small>",
    )
    coin: str = Query(
        ...,
        description="Please enter the valid coin. All the supported coins with their respective exchanges can be fetched via “/catalog” endpoint.",
    )
    lookback: Lookback_Oi_Profile = Query("d", description="Please select the valid lookback.")
    profileType: ProfileType_OI = Query(..., description="Please select the valid profile type.")
    precision: Precision = Query("0", description="Please select the precision.")

    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class VolumeProfileRequest(BaseModel):
    exchange: str = Query(
        ...,
        description="<small>Please enter the valid exchange, you can enter single exchange, All the supported exchanges with their respective coins can be fetched via “/catalog” endpoint.</small>",
    )
    coin: str = Query(
        ...,
        description="Please enter the valid coin. All the supported coins with their respective exchanges can be fetched via “/catalog” endpoint.",
    )
    lookback: Lookback_Oi_Profile = Query("d", description="Please select the valid lookback.")
    profileType: ProfileType_Volume = Query(..., description="Please select the valid profile type.")
    precision: Precision = Query("0", description="Please select the precision.")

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
