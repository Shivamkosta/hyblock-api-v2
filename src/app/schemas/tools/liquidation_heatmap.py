from datetime import datetime, timezone
from typing import Optional

from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic_core.core_schema import ValidationInfo

from src.app.core.constants import INTERVALS, LEVERAGE, LOOKBACK_MAPPER, exchange_mapping
from src.app.core.enums import Lookback, OHLCGraph, Scaling
from src.app.core.utilities.data_helper import get_exchange_alias
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.schemas.common.base_request import CoinExchangeModel
from src.app.schemas.common.metadata import MetaDataExchanges


class LiquidationHeatmapRequest(CoinExchangeModel):
    lookback: Lookback = Field(
        Query(
            Lookback.TWELVE_HOUR.value,
            description="Please select the valid lookback: <br> `12h`: `12 hours | 1 Min timeframe` <br> `1d`: `1 day | 5 Min timeframe` <br> `3d`: `3 days | 5 Min timeframe` <br> `7d`: `7 days | 5 Min timeframe` <br> `1m`: `1 Month | 15 Min timeframe` <br> `3m`: `3 Months | 1 Hr timeframe` <br> `6m`: `6 Months | 4 Hrs timeframe` <br> `1y`: `1 year | 1 Day timeframe` <br> `2y`: `2 years | 1 Day timeframe`",
        )
    )
    leverage: str = Field(
        Query(
            "all",
            description="Please enter the valid leverage: <br> `L1`: `Highest Leverage` <br> `L2`: `High Leverage` <br> `L3`: `Medium Leverage` <br> `L4`: `Low Leverage` <br> `L5`: `Lowest Leverage` <br> `all`: `L1,L2,L3,L4,L5` <br>"
            'Available values: "L1, L2, L3, L4, L5"',
        )
    )
    ohlcgraph: OHLCGraph = Field(Query(OHLCGraph.BINANCE.value, description="Please select an exchange for the ohlcgraph."))
    scaling: Scaling = Field(Query("relative", description='Please enter valid scale, (e.g. "relative", "max")'))
    timestamp: Optional[int] = Field(Query(None, description="Please enter the valid timestamp.If you do not enter any timestamp, the default will be the current time (e.g. 1751328000)."))

    @field_validator("ohlcgraph")
    def check_ohlcgraph(cls, value: str, values):
        value = value.strip() if value else value
        exchange_list = [ex.strip().lower() for ex in value.split(",") if ex.strip()]
        raw_exchange = values.data.get("exchange", "")
        exchanges = [ex.strip().lower() for ex in raw_exchange.split(",") if ex.strip()]
        if not exchanges:
            exchanges = ["binance", "bitmex", "bybit"]

        ohlc_exch = get_exchange_alias(exchange_list[0])
        if not ohlc_exch:
            raise raise_http_exception(
                status_code=422,
                error_code="INVALID_INPUT",
                message="Invalid ohlcgraph exchange provided.",
            )

        if ohlc_exch not in exchanges:
            raise raise_http_exception(
                status_code=422,
                error_code="INVALID_INPUT",
                message="ohlcgraph and exchange must be same.",
            )

        value = exchange_mapping.get(ohlc_exch, ohlc_exch)
        return value.lower()

    @field_validator("leverage")
    def check_leverage(cls, value: str):
        if value == "all":
            return LEVERAGE
        leverage_list = [l.lower().strip() for l in value.split(",")]
        for idx, lev in enumerate(leverage_list):
            if lev not in LEVERAGE:
                raise_http_exception(status_code=422, error_code="INVALID_INPUT", message=f"{lev} is not a valid leverage. It should be one of {LEVERAGE}.")
            else:
                leverage_list[idx] = lev
        return leverage_list

    @field_validator("timestamp")
    def check_timestamp(cls, value: int | None, values: ValidationInfo):
        # Convert empty value to the current timestamp
        if value in (None, ""):
            current_date = datetime.now(timezone.utc)
            lookback = values.data.get("lookback", "12h")
            mapped_lookback = LOOKBACK_MAPPER.get(lookback, lookback)
            lookback_seconds = INTERVALS.get(mapped_lookback)
            rounded_timestamp = int(current_date.timestamp() - (current_date.timestamp() % lookback_seconds))
            timestamp = rounded_timestamp - 120
            return timestamp

        # Get lookback value and map it
        lookback = values.data.get("lookback", "12h")
        mapped_lookback = LOOKBACK_MAPPER.get(lookback, lookback)
        lookback_seconds = INTERVALS.get(mapped_lookback)

        if not lookback_seconds:
            raise_http_exception(status_code=422, error_code="INVALID_INPUT", message=f"Lookback period '{lookback}' is not valid.")

        current_time = int(datetime.now(timezone.utc).timestamp())

        # Ensure timestamp is within valid range
        if value > current_time:
            raise_http_exception(status_code=422, error_code="INVALID_INPUT", message=f"Timestamp {value} is out of range. It should be within the last {lookback} from the current time.")

        return value

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class LiquidationHeatmap(BaseModel):
    timestamp: int
    size: float
    startingPrice: float
    endingPrice: float
    side: str

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "timestamp": 1756711560,
                "size": 37116941.87,
                "startingPrice": 106775.0,
                "endingPrice": 106800.0,
                "side": "long",
            }
        }
    )


class LiquidationHeatmapResponse(BaseModel):
    data: list[LiquidationHeatmap]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "data": [
                    {
                        "timestamp": 1756711560,
                        "size": 37116941.87,
                        "startingPrice": 106775.0,
                        "endingPrice": 106800.0,
                        "side": "long",
                    }
                ],
                "metadata": {"exchanges": [exchange_mapping["binance"]]},
            }
        }
    )
