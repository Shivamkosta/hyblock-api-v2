from pydantic import BaseModel

from src.app.schemas.common.base_request import BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class TraderSentimentGapRequest(BaseRequestModel):
    class Config:
        json_schema_extra = {"example": {"exchange": "binancestable", "coin": "BTC", "timeframe": "1m", "limit": 50}}


class TraderSentimentGap(BaseModel):
    openDate: int
    trader_sentiment_gap: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1736161800, "trader_sentiment_gap": 4.175000000000004}}


class TraderSentimentGapResponse(BaseModel):
    data: list[TraderSentimentGap]
    metadata: MetaDataExchanges

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1736161800, "trader_sentiment_gap": 4.175000000000004}], "metadata": {"exchanges": ["binancestable"]}}}
