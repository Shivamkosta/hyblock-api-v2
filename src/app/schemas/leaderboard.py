from fastapi import Query
from pydantic import BaseModel, Field

from src.app.schemas.common.base_request import BaseRequestModel


class LeaderBoardRequest(BaseRequestModel):
    user: str = Field(
        Query(
            "all",
            description="You can enter leaderboard notional roe profit user, By default: all",
        )
    )

    class Config:
        json_schema_extra = {"example": {"exchange": "bitmex", "timeframe": "1m", "limit": 50}}


class LeaderboardNotionalRoe(BaseModel):
    openDate: int
    total: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1665047820, "total": 5951677969310}}


class LeaderboardNotionalRoeMetadata(BaseModel):
    exchanges: list[str]

    class Config:
        json_schema_extra = {"example": {"exchanges": ["binance"]}}


class LeaderboardNotionalRoeResponse(BaseModel):
    data: list[LeaderboardNotionalRoe]
    metadata: LeaderboardNotionalRoeMetadata

    class Config:
        json_schema_extra = {"example": {"data": [{"openDate": 1665047820, "total": 5951677969310}], "metadata": {"exchanges": ["binance"]}}}
