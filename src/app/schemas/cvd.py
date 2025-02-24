from fastapi import Query
from pydantic import BaseModel, field_validator

from src.app.core.constants import BUCKET
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.schemas.common.base_request import BaseRequestModel


class VolumeRequest(BaseRequestModel):
    bucket: str = Query(
        "all",
        description="You can enter one or multiple buckets with comma separated, you can add the buckets. so if user types in 1,2,3 it will do 1+2+3 as a sum.",
    )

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

    class Config:
        json_schema_extra = {
            "example": {
                "exchange": "binance",
                "coin": "BTC",
                "timeframe": "1m",
                "limit": 50,
            }
        }


class AnchoredCvdRequest(BaseRequestModel):
    bucket: str = Query(
        "all",
        description="You can enter one or multiple buckets with comma separated, you can add the buckets. so if user types in 1,2,3 it will do 1+2+3 as a sum.",
    )
    anchor: str = Query(
        default="1d",
        description="Please enter the anchor period (e.g. 1d, 1h, 4h). If you do not enter any value the default will be '1d'.",
    )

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

    class Config:
        json_schema_extra = {
            "example": {
                "exchange": "binance",
                "coin": "BTC",
                "timeframe": "1m",
                "limit": 50,
            }
        }


class BuyVolumeResponse(BaseModel):
    openDate: int
    buyVolume: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1665047820, "buyVolume": 39101.67570000001}}


class SellVolumeResponse(BaseModel):
    openDate: int
    sellVolume: float

    class Config:
        json_schema_extra = {
            "example": {
                "openDate": 1665047820,
                "sellVolume": 1798220.5481000019,
            }
        }


class VolumeDeltaResponse(BaseModel):
    openDate: int
    volumeDelta: float

    class Config:
        json_schema_extra = {
            "example": {
                "openDate": 1682269200,
                "volumeDelta": 512487.5497999983,
            }
        }


class AnchoredCVDResponse(BaseModel):
    openDate: int
    cumulativeDelta: float

    class Config:
        json_schema_extra = {
            "example": {
                "openDate": 1682269200,
                "cumulativeDelta": 512487.5497999983,
            }
        }
