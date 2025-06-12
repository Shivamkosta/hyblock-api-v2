from datetime import datetime, timezone
from typing import Optional

from fastapi import Query
from pydantic import BaseModel, Field, field_validator, model_validator

from src.app.core.enums import Leverage, Position, Tier
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.schemas.common.base_request import CoinExchangeModel
from src.app.schemas.common.metadata import MetaDataExchanges


def validate_timestamp(timestamp):
    try:
        datetime.fromtimestamp(int(timestamp))
        return True
    except Exception:
        return False


def date_floor(date, timeframe_in_min):
    TWO = 2
    if timeframe_in_min == TWO:
        return datetime.fromtimestamp((int(date) - (int(date) % 60)) - 60)
    else:
        return datetime.fromtimestamp(int(date) - (int(date) % (timeframe_in_min * 60)))


def is_non_numeric(value):
    try:
        float(value)
        return False
    except (ValueError, TypeError):
        return True


OIDV_EXPECTED_LENGTH = 2
MAX_OPEN_DURATION = 99
MIN_OPEN_DURATION = 0


class LiquidationLevelsTVRequest(CoinExchangeModel):
    coin: str = Field(
        Query(..., description="The valid coin for which liquidation levels are requested; all supported coins with their respective exchanges can be fetched via the “/catalog” endpoint.")
    )
    exchange: str = Field(
        Query(
            default=...,
            description="The valid exchange(s) for the coin. Multiple exchanges can be entered as a comma-separated list. All supported exchanges with their respective coins can be fetched via the “/catalog” endpoint.",
        )
    )
    timestamp: Optional[int] = Field(Query(None, description="Please enter a valid timestamp. Default will be the current time."))
    leverage: Leverage = Field(
        Query(
            default="All",
            description="The leverage level(s) for the liquidation levels. Multiple values can be entered as a comma-separated list.",
        )
    )
    position: Position = Field(
        Query(
            default="All",
            description="The position type for the liquidation levels. Only a single value is allowed.",
        )
    )
    tier: Tier = Field(
        Query(
            default=1,
            description="The size tier of the liquidation levels, with tier 1 being the smallest (most granular) and tier 3 being the largest (least granular).",
        )
    )
    openDuration: int = Field(
        Query(
            default=14,
            description="The duration (in days) that the liquidation level has been open. Must be a positive integer up to 99. Filters liquidation levels based on how recently they opened.",
        )
    )
    oidv: str = Field(
        Query(
            "-1,1",
            description="The open interest delta divided by volume, representing the ratio of positions entering or exiting on that volume. A tuple of two floats between -1 and 1 (e.g., [0, 1], [-1, 1], [-0.2, 0.2]) to filter for positive open interest delta when positive.",
        )
    )

    @field_validator("openDuration")
    def check_open_duration(cls, value: int):
        if value > MAX_OPEN_DURATION or value < MIN_OPEN_DURATION:
            return raise_http_exception(status_code=422, error_code="INVALID_INPUT", message=f"Invalid openDuration: '{value}' must be between {MIN_OPEN_DURATION} and {MAX_OPEN_DURATION}.")
        return value

    @field_validator("oidv")
    def check_oidv(cls, value: str):
        values = [x.strip() for x in value.split(",") if x.strip()]
        if len(values) != OIDV_EXPECTED_LENGTH or is_non_numeric(values[0]) or is_non_numeric(values[1]):
            return raise_http_exception(status_code=422, error_code="INVALID_INPUT", message="Invalid oidv: Must be exactly two comma-separated numbers in the range between -1 to 1.")
        values = sorted([float(x) for x in values])
        if values[0] < -1 or values[1] > 1:
            return raise_http_exception(status_code=422, error_code="INVALID_INPUT", message=f"Invalid oidv: '{values}' must be in the range between -1 to 1.")
        return values

    @model_validator(mode="before")
    def check_timestamp(cls, values):
        open_duration = values.get("openDuration", 0)
        timestamp = values.get("timestamp")

        current_time = int(datetime.now(timezone.utc).timestamp())
        floored_now = int(date_floor(current_time, 2).timestamp())  # nearest 5 min

        if timestamp in (None, ""):
            # Subtract openDuration in days (converted to seconds)
            timestamp = floored_now - open_duration * 86400
        else:
            if not validate_timestamp(timestamp):
                raise raise_http_exception(status_code=422, error_code="INVALID_INPUT", message=f"Invalid timestamp format: {timestamp}")
            timestamp = int(date_floor(int(timestamp), 1).timestamp())  # nearest minute

            # Ensure not in the future
            if timestamp > current_time:
                raise raise_http_exception(status_code=422, error_code="INVALID_INPUT", message=f"Timestamp {timestamp} is in the future.")

            # Ensure it's within openDuration days
            min_valid_timestamp = floored_now - open_duration * 86400
            if timestamp < min_valid_timestamp:
                raise raise_http_exception(status_code=422, error_code="INVALID_INPUT", message=f"Timestamp {timestamp} is older than the allowed duration of {open_duration} days.")

        values["timestamp"] = timestamp
        return values

    class Config:
        json_schema_extra = {"example": {"exchange": "binancestable", "coin": "BTC", "timeframe": "1m", "limit": 50}}

    pass


class LiquidationLevelsTV(BaseModel):
    timestamp: int
    creationDate: float
    tier: int
    price: float
    leverage: str
    side: str
    openDuration: int

    class Config:
        json_schema_extra = {"example": {"timestamp": 1665047820, "creationDate": 1664972100, "tier": 1, "price": 90705.260499999997, "leverage": "high", "side": "long", "openDuration": 81600}}


class LiquidationLevelsTVResponse(BaseModel):
    data: list[LiquidationLevelsTV]
    metadata: MetaDataExchanges

    class Config:
        json_schema_extra = {
            "example": {
                "data": [
                    {"timestamp": 1665047820, "creationDate": 1664972100, "tier": 1, "price": 90705.260499999997, "leverage": "high", "side": "long", "openDuration": 81600},
                ],
                "metadata": {"exchanges": ["binancestable"]},
            }
        }
