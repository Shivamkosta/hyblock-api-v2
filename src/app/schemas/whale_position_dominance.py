from pydantic import BaseModel

from src.app.schemas.common.base_request import BaseRequestModel


class WhalePositionDominanceRequest(BaseRequestModel):
    class Config:
        json_schema_extra = {"example": {"exchange": "binance", "coin": "BTC", "timeframe": "1m", "limit": 50}}


class WhalePositionDominance(BaseModel):
    openDate: int
    whale_position_dominance: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1736232600, "whale_position_dominance": 17.020000000000003}}


class WhalePositionDominanceMetadata(BaseModel):
    exchanges: list[str]

    class Config:
        json_schema_extra = {"example": {"exchanges": ["binance"]}}


class WhalePositionDominanceResponse(BaseModel):
    data: list[WhalePositionDominance]
    metadata: WhalePositionDominanceMetadata

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1736232600, "whale_position_dominance": 17.020000000000003}], "metadata": {"exchanges": ["binance"]}}}
