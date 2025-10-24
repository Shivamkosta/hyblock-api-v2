from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from src.app.core.constants import exchange_mapping
from src.app.schemas.common.base_request import AdvanceFilterWithoutAnchorModel, CommonRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class LeaderBoardRequest(AdvanceFilterWithoutAnchorModel, CommonRequestModel):
    exchange: str = Field(Query(default="bitmex", include_in_schema=False))
    coin: str = Field(Query(default="btc", include_in_schema=False))
    user: str = Field(
        Query(
            "all",
            description="You can enter leaderboard notional roe profit user, By default: all",
        )
    )

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["bitmex"], "timeframe": "1m", "limit": 50}})


class LeaderboardNotionalRoe(BaseModel):
    openDate: int
    total: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1665047820, "total": 5951677969310}})


class LeaderboardNotionalProfitResponse(BaseModel):
    data: list[LeaderboardNotionalRoe]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1665047820, "total": 5951677969310}], "metadata": {"exchanges": [exchange_mapping["bitmex"]]}}})


class LeaderboardROEProfitResponse(BaseModel):
    data: list[LeaderboardNotionalRoe]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1757462400, "total": 203236.97120665835}], "metadata": {"exchanges": [exchange_mapping["bitmex"]]}}})
