from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.app.core.constants import exchange_mapping
from src.app.core.enums import Normalize
from src.app.schemas.common.base_request import CommonRequestModel
from src.app.schemas.common.metadata import MetaDataExchanges


class WBTCMintBurnRequest(CommonRequestModel):
    member: str = Field(
        Query(
            "all",
            description="You can enter wbtc mint burn member position, By default: all",
        )
    )
    exchange: str = Field(Query(default="bitmex", include_in_schema=False))
    coin: str = Field(Query(default="btc", include_in_schema=False))
    normalize: Normalize = Field(
        Query(
            Normalize.FALSE.value,
            description="Controls normalization of the indicator value.\n\n"
            "- `true`: Normalize using the coin's own historical min/max with the formula `(value - min) / (max - min)`.\n"
            "- `false`: Use the precomputed market-level value of the indicator without applying any normalization.\n",
        )
    )

    @field_validator("normalize")
    def normalize_fields(cls, values):
        values["coin"] = values.get("coin", "").lower()
        values["exchange"] = values.get("exchange", "").lower()
        return values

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
