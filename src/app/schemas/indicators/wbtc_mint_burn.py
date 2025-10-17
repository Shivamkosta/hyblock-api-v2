from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from src.app.core.constants import exchange_mapping
from src.app.schemas.common.base_request import AdvanceFilterWithoutAnchorModel, CommonRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class WBTCMintBurnRequest(AdvanceFilterWithoutAnchorModel, CommonRequestModel):
    member: str = Field(
        Query(
            "all",
            description="You can enter wbtc mint burn member position, By default: all",
        )
    )
    exchange: str = Field(Query(default="bitmex", include_in_schema=False))
    coin: str = Field(Query(default="btc", include_in_schema=False))

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["bitmex"], "timeframe": "1m", "limit": 50}})


class WBTCMintBurn(BaseModel):
    openDate: int
    mint: float
    burn: float

    model_config = ConfigDict(json_schema_extra={"example": {"openDate": 1693540800, "mint": 9984000000, "burn": 0}})


class WBTCMintBurnResponse(BaseModel):
    data: list[WBTCMintBurn]
    metadata: MetaDataExchanges

    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"openDate": 1693540800, "mint": 9984000000, "burn": 0}], "metadata": {"exchanges": [exchange_mapping["bitmex"]]}}})
