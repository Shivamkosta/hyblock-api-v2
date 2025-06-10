from pydantic import BaseModel

from src.app.schemas.common.base_request import BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class KlinesRequest(BaseRequestModel):
    class Config:
        json_schema_extra = {"example": {"coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class Klines(BaseModel):
    openDate: int
    open: float
    close: float
    high: float
    low: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1692344580, "open": 56.31, "close": 56.27, "high": 56.32, "low": 56.27}}


class KlinesResponse(BaseModel):
    data: list[Klines]
    metadata: MetaDataExchanges

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1692344580, "open": 56.31, "close": 56.27, "high": 56.32, "low": 56.27}], "metadata": {"exchanges": ["binancestable"]}}}
