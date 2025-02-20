from fastapi import Query

from src.app.schemas.common.base_request import BaseRequestModel
from pydantic import BaseModel, field_validator


class KlinesRequest(BaseRequestModel):

    class Config:
        json_schema_extra = {
            "example": {
                "coin": "BTC",
                "timeframe": "1m",
                "limit": 50
            }
        }
    pass

class KlineResponseModel(BaseModel):
    openDate: int
    open: float
    close: float
    high: float
    low: float

    class Config:
        json_schema_extra = {
            "example": {
                "openDate": 1692344580,
                "open": 56.31,
                "close": 56.27,
                "high": 56.32,
                "low": 56.27
            }
        }