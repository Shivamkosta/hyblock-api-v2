from pydantic import BaseModel

from src.app.schemas.common.base_request import BaseRequestModel

min_depth = 1


class PreviousLevelRequest(BaseRequestModel):
    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}


class PreviousLevel(BaseModel):
    openDate: int
    pdOpen: float
    pdHigh: float
    pdLow: float
    pdEq: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1691366700, "pdOpen": 29075.9, "pdHigh": 29274.5, "pdLow": 28682.3, "pdEq": 28978.4}}


class PreviousLevelMetadata(BaseModel):
    exchanges: list[str]

    class Config:
        json_schema_extra = {"example": {"exchanges": ["binance"]}}


class PreviousLevelResponse(BaseModel):
    data: list[PreviousLevel]
    metadata: PreviousLevelMetadata

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1691366700, "pdOpen": 29075.9, "pdHigh": 29274.5, "pdLow": 28682.3, "pdEq": 28978.4}], "metadata": {"exchanges": ["binance"]}}}
