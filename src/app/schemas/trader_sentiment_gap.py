from pydantic import BaseModel

from src.app.schemas.common.base_request import BaseRequestModel


class TraderSentimentGapRequest(BaseRequestModel):
    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}


class TraderSentimentGap(BaseModel):
    openDate: int
    trader_sentiment_gap: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1736161800, "trader_sentiment_gap": 4.175000000000004}}


class TraderSentimentGapMetadata(BaseModel):
    exchanges: list[str]

    class Config:
        json_schema_extra = {"example": {"exchanges": ["binance"]}}


class TraderSentimentGapResponse(BaseModel):
    data: list[TraderSentimentGap]
    metadata: TraderSentimentGapMetadata

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1736161800, "trader_sentiment_gap": 4.175000000000004}], "metadata": {"exchanges": ["binance"]}}}
