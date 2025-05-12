from fastapi import Query
from pydantic import BaseModel

from src.app.schemas.common.base_request import BaseRequestModel


class WBTCMintBurnRequest(BaseRequestModel):
    member: str = Query(
        "all",
        description="You can enter wbtc mint burn member position, By default: all",
    )

    class Config:
        json_schema_extra = {"example": {"exchange": "bitmex", "timeframe": "1m", "limit": 50}}


class WBTCMintBurn(BaseModel):
    openDate: int
    mint: float
    burn: float

    class Config:
        json_schema_extra = {"example": {"openDate": 1693540800, "mint": 9984000000, "burn": 0}}


class WBTCMintBurnResponse(BaseModel):
    data: list[WBTCMintBurn]
