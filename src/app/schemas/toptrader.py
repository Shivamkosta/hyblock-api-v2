from pydantic import BaseModel

from src.app.schemas.common.base_request import BaseRequestModel


class TTRequest(BaseRequestModel):
    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}


class TopTrader(BaseModel):
    openDate: int
    longPct: float
    shortPct: float
    lsRatio: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1665047820, "longPct": 56.599999999999994, "shortPct": 43.4, "lsRatio": 1.304147465437788}}
