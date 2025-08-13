from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from src.app.core.constants import exchange_mapping


class DataAvailabilityRequest(BaseModel):
    endpoint_name: str = Field(Query(..., description="Please enter valid endpoint name."))
    coin: str = Field(
        Query(
            ...,
            description="Please enter the valid coin. All the supported coins with their respective exchanges can be fetched via `/catalog` endpoint.",
        )
    )

    model_config = ConfigDict(json_schema_extra={"example": {"endpoint_name": "slippage", "coin": "BTC"}})

    pass


class DataAvailability(BaseModel):
    availability_from: str
    exchange: str
    symbol: str

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "exchange": exchange_mapping["binance"],
                "symbol": "btcusdt",
                "availability_from": "2023-12-06 10:15:00",
            }
        }
    )
