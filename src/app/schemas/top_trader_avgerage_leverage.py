from pydantic import BaseModel

from src.app.schemas.common.base_request import BaseRequestModel


class TopTraderAverageLeverageRequest(BaseRequestModel):
    class Config:
        json_schema_extra = {"example": {"exchange": "okx", "coin": "BTC", "timeframe": "1m", "limit": 50}}


class TopTraderAverageLeverageUsed(BaseModel):
    openDate: int
    avgLongLev: float
    avgShortLev: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1665047820, "avgLongLev": 8.591, "avgShortLev": 10.07}}


class TopTraderAverageLeverageUsedResponse(BaseModel):
    data: list[TopTraderAverageLeverageUsed]


class TopTraderAverageLeverageDelta(BaseModel):
    openDate: int
    avgLevDelta: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1665047820, "avgLevDelta": -1.479}}


class TopTraderAverageLeverageDeltaResponse(BaseModel):
    data: list[TopTraderAverageLeverageDelta]
