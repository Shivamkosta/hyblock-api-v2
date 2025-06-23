from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field, RootModel


class CatalogRequest(BaseModel):
    endpointName: str = Field(
        Query(
            "all",
            description="Please enter valid endpointName.",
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

    model_config = ConfigDict(json_schema_extra={"example": {"endpointName": "buyVolume", "exchange": "binancestable", "symbol": "btc"}})

    pass


class Catalog(RootModel[dict[str, list[str]]]):
    model_config = {"json_schema_extra": {"example": {"binancestable": ["btc", "eth"]}}}


class CatalogResponse(BaseModel):
    data: Catalog
