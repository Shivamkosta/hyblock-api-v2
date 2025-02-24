from fastapi import Query
from pydantic import BaseModel, field_validator

from src.app.core.constants import DEPTH
from src.app.core.enums import MarketType
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.schemas.common.base_request import BaseRequestModel

min_depth = 1


class OBRequest(BaseRequestModel):
    depth: str = Query(
        "0,5",
        description="You can enter one or more than two depth with comma separated, you can add the depth. so if user types in 1,2 it will do 1+2 as a sum.",
    )
    marketTypes: MarketType = Query(
        "all",
        description="Please select the valid marketTypes (e.g. All, Spot, Perpetuals).",
    )

    @field_validator("depth")
    def check_depth(cls, value: str):
        depth_list = [d.strip() for d in value.split(",")]
        if len(depth_list) > min_depth:
            raise_http_exception(
                status_code=422,
                error_code="INVALID_INPUT",
                message="The depth field cannot have more than two values.",
            )
        depth_list = [d for d in depth_list if d != "0"]
        for idx, dep in enumerate(depth_list):
            if dep not in DEPTH:
                raise_http_exception(
                    status_code=422,
                    error_code="INVALID_INPUT",
                    message=f"{dep} is not a valid depth. It should be one of {list(DEPTH.keys())}.",
                )
            else:
                depth_list[idx] = DEPTH[dep]
        return depth_list

    class Config:
        json_schema_extra = {
            "example": {
                "exchange": "binance",
                "coin": "BTC",
                "timeframe": "1m",
                "limit": 50,
            }
        }


class BidAskSpreadRequest(BaseRequestModel):
    class Config:
        json_schema_extra = {
            "example": {
                "exchange": "binance",
                "coin": "BTC",
                "timeframe": "1m",
                "limit": 50,
            }
        }


class BidAsk(BaseModel):
    openDate: int
    bid: float
    ask: float

    class Config:
        json_schema_extra = {
            "example": {
                "openDate": 1724223600,
                "ask": 347768395.98476046,
                "bid": 481190189.74814093,
            }
        }


class BidAskRatio(BaseModel):
    openDate: int
    bidAskRatio: float

    class Config:
        json_schema_extra = {
            "example": {
                "openDate": 1665047820,
                "bidAskRatio": 0.14752672038637354,
            }
        }


class BidAskDelta(BaseModel):
    openDate: int
    bidAskDelta: float

    class Config:
        json_schema_extra = {
            "example": {
                "openDate": 1695711720,
                "bidAskDelta": -35945460.68240702,
            }
        }


class BidAskRatioDiff(BaseModel):
    openDate: int
    bidAskRatioDiff: float

    class Config:
        json_schema_extra = {
            "example": {
                "openDate": 1665047820,
                "bidAskRatioDiff": -163215377.8376366,
            }
        }


class CombinedBook(BaseModel):
    openDate: int
    combinedBook: float

    class Config:
        json_schema_extra = {
            "example": {
                "openDate": 1695717720,
                "combinedBook": 589398610.0514098,
            }
        }


class AsksIncreaseDecrease(BaseModel):
    openDate: int
    asks_increase_decrease: float

    class Config:
        json_schema_extra = {
            "example": {
                "openDate": 1695717720,
                "asks_increase_decrease": 5048640.743506074,
            }
        }


class BidsIncreaseDecrease(BaseModel):
    openDate: int
    bids_increase_decrease: float

    class Config:
        json_schema_extra = {
            "example": {
                "openDate": 1695717720,
                "bids_increase_decrease": 5048640.743506074,
            }
        }


class BidAskSpread(BaseModel):
    openDate: int
    max: float
    avgSpread: float

    class Config:
        json_schema_extra = {
            "example": {
                "openDate": 1698326940,
                "max": 0.27843641118409124,
                "avgSpread": 0.27843641118409124,
            }
        }
