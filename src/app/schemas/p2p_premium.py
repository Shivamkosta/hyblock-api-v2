from pydantic import BaseModel

from src.app.schemas.common.base_request import BaseRequestModel


class PremiumP2PRequest(BaseRequestModel):
    class Config:
        json_schema_extra = {"example": {"exchange": "okx", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class PremiumP2P(BaseModel):
    openDate: int
    usdcPremium: float
    usdtPremium: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1691987220, "usdcPremium": 100.95, "usdtPremium": 100.6}}


class PremiumP2PMetadata(BaseModel):
    exchanges: list[str]

    class Config:
        json_schema_extra = {"example": {"exchanges": ["binance"]}}


class PremiumP2PResponse(BaseModel):
    data: list[PremiumP2P]
    metadata: PremiumP2PMetadata

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1691987220, "usdcPremium": 100.95, "usdtPremium": 100.6}], "metadata": {"exchanges": ["binance"]}}}
