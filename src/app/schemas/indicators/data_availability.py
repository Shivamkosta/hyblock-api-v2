from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from src.app.core.constants import exchange_mapping


class DataAvailabilityRequest(BaseModel):
    endpointName: str = Field(Query(..., description="Please enter valid endpointName."))
    coin: str = Field(
        Query(
            ...,
            description="Please enter the valid coin. All the supported coins with their respective exchanges can be fetched via `/catalog` endpoint.",
        )
    )

    model_config = ConfigDict(json_schema_extra={"example": {"endpoint_name": "slippage", "coin": "BTC"}})

    pass


class DataAvailability(BaseModel):
    availabilityFrom: str
    exchange: str
    symbol: str

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "symbol": "btcusdt", "availabilityFrom": "2023-12-06 10:15:00"}})


class DataAvailabilityResponse(BaseModel):
    data: list[DataAvailability]
    model_config = ConfigDict(json_schema_extra={"example": {"data": [{"availabilityFrom": "2023-12-06 10:15:00", "exchange": exchange_mapping["binance"], "symbol": "btcusdt"}]}})
