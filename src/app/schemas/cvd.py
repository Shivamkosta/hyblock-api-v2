from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.app.core.constants import BUCKET
from src.app.core.enums import Anchor, MarketType
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.schemas.common.base_request import BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class VolumeRequest(BaseRequestModel):
    marketTypes: MarketType = Field(Query("all", description="Please select the valid marketTypes (e.g. All, Spot, Perpetuals)."))
    bucket: str = Field(
        Query(
            "all",
            description="You can enter one or multiple buckets with comma separated, you can add the buckets. so if user types in 1,2,3 it will do 1+2+3 as a sum.",
        )
    )
    marketTypes: MarketType = Field(Query("all", description="Please select the valid marketTypes (e.g. All, Spot, Perpetuals)."))

    @field_validator("bucket")
    def check_bucket(cls, value):
        bucket_list = [b.strip() for b in value.split(",")]
        for idx, buc in enumerate(bucket_list):
            if buc not in BUCKET:
                raise_http_exception(
                    status_code=422,
                    error_code="INVALID_INPUT",
                    message=f"{buc} is not a valid bucket. It should be one of {list(BUCKET.keys())}",
                )
            else:
                bucket_list[idx] = BUCKET[buc]
        return bucket_list

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": "binancestable", "coin": "BTC", "timeframe": "1m", "limit": 50}})


class AnchoredCvdRequest(BaseRequestModel):
    bucket: str = Field(
        Query(
            "all",
            description="You can enter one or multiple buckets with comma separated, you can add the buckets. so if user types in 1,2,3 it will do 1+2+3 as a sum.",
        )
    )
    anchor: Anchor = Field(
        Query(
            default="1d",
            description="Please enter the anchor period (e.g. 1d, 1h, 4h). If you do not enter any value the default will be '1d'.",
        )
    )
    marketTypes: MarketType = Field(Query("all", description="Please select the valid marketTypes (e.g. All, Spot, Perpetuals)."))

    @field_validator("bucket")
    def check_bucket(cls, value):
        bucket_list = [b.strip() for b in value.split(",")]
        for idx, buc in enumerate(bucket_list):
            if buc not in BUCKET:
                raise_http_exception(
                    status_code=422,
                    error_code="INVALID_INPUT",
                    message=f"{buc} is not a valid bucket. It should be one of {list(BUCKET.keys())}.",
                )
            else:
                bucket_list[idx] = BUCKET[buc]
        return bucket_list

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": "binancestable", "coin": "BTC", "timeframe": "1m", "limit": 50}})


class BuyVolume(BaseModel):
    openDate: int
    buyVolume: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1665047820, "buyVolume": 39101.67570000001}})


class BuyVolumeResponse(BaseModel):
    data: list[BuyVolume]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1665047820, "buyVolume": 39101.67570000001}], "metadata": {"exchanges": ["binancestable"]}}})


class SellVolume(BaseModel):
    openDate: int
    sellVolume: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1665047820, "sellVolume": 1798220.5481000019}})


class SellVolumeResponse(BaseModel):
    data: list[SellVolume]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1665047820, "sellVolume": 1798220.5481000019}], "metadata": {"exchanges": ["binancestable"]}}})


class VolumeDelta(BaseModel):
    openDate: int
    volumeDelta: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1682269200, "volumeDelta": 512487.5497999983}})


class VolumeDeltaResponse(BaseModel):
    data: list[VolumeDelta]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1682269200, "volumeDelta": 512487.5497999983}], "metadata": {"exchanges": ["binancestable"]}}})


class AnchoredCVD(BaseModel):
    openDate: int
    cumulativeDelta: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1682269200, "cumulativeDelta": 512487.5497999983}})


class AnchoredCVDResponse(BaseModel):
    data: list[AnchoredCVD]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1682269200, "cumulativeDelta": 512487.5497999983}], "metadata": {"exchanges": ["binancestable"]}}})
