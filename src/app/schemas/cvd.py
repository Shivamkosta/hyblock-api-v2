from typing import List, Optional, Union

from fastapi import Query
from pydantic import field_validator, Field
from pydantic import BaseModel
from src.app.core.enums import Bucket, Exchange
from src.app.schemas.common.base_request import BaseRequestModel


class VolumeRequest(BaseRequestModel):
    exchange: Exchange = Query(..., description="<small>Please enter the valid exchange, you can enter single exchange, All the supported exchanges with their respective coins can be fetched via “/catalog” endpoint.</small>")
    bucket: Union[str, List[int]] = Query("0", description="You can enter one or multiple buckets with comma separated, you can add the buckets. so if user types in 1,2,3 it will do 1+2+3 as a sum.")

    # Override this validator from BaseRequestModel
    @field_validator('exchange')
    def check_exchange(cls, value):
        exchange_list = value.split(',')
        for exchange in exchange_list:
            if exchange not in Exchange:
                raise ValueError(f"{value} is not a valid exchange.")
        return exchange_list

    @field_validator('bucket')
    def check_bucket(cls, value):
        bucket_list = [int(b.strip()) for b in value.split(',')]
        for bucket in bucket_list:
            if bucket not in [b.value for b in Bucket]:
                raise ValueError(f"{value} is not a valid bucket.")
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
