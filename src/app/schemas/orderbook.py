from typing import List, Optional, Union

from fastapi import Query
from pydantic import field_validator, Field
from pydantic import BaseModel
from src.app.core.enums import Bucket, Exchange
from src.app.schemas.common.base_request import BaseRequestModel

class OBRequest(BaseRequestModel):
    exchange: Exchange = Query(..., description="<small>Please enter the valid exchange, you can enter single exchange, All the supported exchanges with their respective coins can be fetched via “/catalog” endpoint.</small>")
    depth: str = Query("0,5", description="You can enter one or multiple buckets with comma separated, you can add the buckets. so if user types in 1,2,3 it will do 1+2+3 as a sum.")

    # Override this validator from BaseRequestModel
    @field_validator('exchange')
    def check_exchange(cls, value):
        exchange_list = value.split(',')
        for exchange in exchange_list:
            if exchange not in Exchange:
                raise ValueError(f"{value} is not a valid exchange.")
        return exchange_list

    @field_validator('depth')
    def check_bucket(cls, value):
        return value

    class Config:
        json_schema_extra = {
            "example": {
                "exchange": "binance",
                "coin": "BTC",
                "timeframe": "1m",
                "limit": 50
            }
        }


class OBResponse(BaseModel):
    openDate: int
    bid: float
    ask: float

    class Config:
        json_schema_extra = {
            "example": {
              "openDate": 1724223600,
              "ask": 347768395.98476046,
              "bid": 481190189.74814093
            }
        }
