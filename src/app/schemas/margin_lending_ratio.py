from pydantic import BaseModel

from src.app.schemas.common.base_request import BaseRequestModel


class MarginLendingRatioRequest(BaseRequestModel):
    class Config:
        json_schema_extra = {"example": {"exchange": "okx", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class MarginLendingRatio(BaseModel):
    openDate: int
    marginLendingRatio: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1691659200, "marginLendingRatio": 13.7318}}


class MarginLendingRatioMetadata(BaseModel):
    exchanges: list[str]

    class Config:
        json_schema_extra = {"example": {"exchanges": ["binance"]}}


class MarginLendingRatioResponse(BaseModel):
    data: list[MarginLendingRatio]
    metadata: MarginLendingRatioMetadata

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1691659200, "marginLendingRatio": 13.7318}], "metadata": {"exchanges": ["binance"]}}}
