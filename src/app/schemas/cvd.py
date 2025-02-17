from typing import List, Optional, Union

from fastapi import Query, HTTPException
from pydantic import field_validator, Field
from pydantic import BaseModel
from src.app.core.enums import Bucket, Exchange
from src.app.schemas.common.base_request import BaseRequestModel


class VolumeRequest(BaseRequestModel):
    bucket: str = Query("0", description="You can enter one or multiple buckets with comma separated, you can add the buckets. so if user types in 1,2,3 it will do 1+2+3 as a sum.")

    @field_validator('bucket')
    def check_bucket(cls, value):
        bucket_list = [int(b.strip()) for b in value.split(',')]
        for bucket in bucket_list:
            if bucket not in [b.value for b in Bucket]:
                raise HTTPException(status_code=422, detail=f"{value} is not a valid bucket.")
        return bucket_list

    class Config:
        json_schema_extra = {
            "example": {
                "exchange": "binance",
                "coin": "BTC",
                "timeframe": "1m",
                "limit": 50
            }
        }


class BuyVolumeResponse(BaseModel):
    openDate: int
    buyVolume: float

    class Config:
        json_schema_extra = {
            "example": {
                "openDate": 1665047820,
                "buyVolume": 39101.67570000001
            }
        }

class SellVolumeResponse(BaseModel):
    openDate: int
    sellVolume: float

    class Config:
        json_schema_extra = {
            "example": {
              "openDate": 1665047820,
              "sellVolume": 1798220.5481000019
            }
        }
