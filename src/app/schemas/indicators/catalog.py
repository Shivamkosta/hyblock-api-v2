from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field, RootModel

from src.app.core.constants import exchange_mapping


class CatalogRequest(BaseModel):
    endpointName: str = Field(
        Query(
            "all",
            description="Please enter valid endpoint name.",
        )
    )
    exchange: str = Field(
        Query(
            "all",
            description="Please enter valid exchange name, Multiple exchanges are allowed.",
        )
    )
    symbol: str = Field(
        Query(
            "all",
            description="Please enter valid symbol. Multiple symbols are allowed.",
        )
    )

    model_config = ConfigDict(json_schema_extra={"example": {"endpointName": "buyVolume", "exchange": exchange_mapping["binance"], "symbol": "btc"}})

    pass


class Catalog(RootModel[dict[str, list[str]]]):
    model_config = {"json_schema_extra": {"example": {exchange_mapping["binance"]: ["btc", "eth"]}}}


class CatalogResponse(BaseModel):
    data: Catalog
