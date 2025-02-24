from pydantic import BaseModel

from src.app.schemas.common.base_request import BaseRequestModel


class TTRequest(BaseRequestModel):
    class Config:
        json_schema_extra = {
            "example": {
                "exchange": "binance",
                "coin": "BTC",
                "timeframe": "1m",
                "limit": 50,
            }
        }


class BinanceTTResponse(BaseModel):
    openDate: int
    longAccountPct: float
    shortAccountPct: float
    longShortRatio: float

    class Config:
        json_schema_extra = {
            "example": {
                "openDate": 1665047820,
                "longAccountPct": 56.599999999999994,
                "shortAccountPct": 43.4,
                "longShortRatio": 1.304147465437788,
            }
        }
