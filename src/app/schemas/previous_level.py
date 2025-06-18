from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from src.app.schemas.common.base_request import BaseRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges

min_depth = 1


class PreviousLevelRequest(BaseRequestModel):
    exchange: str = Field(
        Query(
            default=..., description="Please enter the valid exchange, you can enter single exchange. All the supported exchanges with their respective coins can be fetched via `/catalog` endpoint."
        )
    )

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": "binancestable", "coin": "BTC", "timeframe": "1m", "limit": 50}})


class PreviousLevel(BaseModel):
    openDate: int
    pdOpen: float
    pdHigh: float
    pdLow: float
    pdEq: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1691366700, "pdOpen": 29075.9, "pdHigh": 29274.5, "pdLow": 28682.3, "pdEq": 28978.4}})


class PreviousLevelResponse(BaseModel):
    data: list[PreviousLevel]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={"example": {"data": [{"openDate": 1691366700, "pdOpen": 29075.9, "pdHigh": 29274.5, "pdLow": 28682.3, "pdEq": 28978.4}], "metadata": {"exchanges": ["binancestable"]}}}
    )
