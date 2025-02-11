from src.app.schemas.common.base_request import BaseRequestModel
from pydantic import BaseModel


class FundingRateRequest(BaseRequestModel):
    class Config:
        json_schema_extra = {
            "example": {
                "exchange": "binance",
                "coin": "BTC",
                "timeframe": "1m",
                "limit": 50
            }
        }
    pass

class FundingRateResponse(BaseModel):
    openDate: int
    fundingRate: float
    predicitiveFundingRate: float

    class Config:
        json_schema_extra = {
            "example": {
              "openDate": 1665047820,
              "fundingRate": 0.0001436,
              "predicitiveFundingRate": 0.0007355
            }
        }