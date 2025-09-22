from datetime import datetime, timezone
from typing import Optional

from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic_core.core_schema import ValidationInfo

from src.app.controllers.tools.liq_level_tool.utils.util import date_floor
from src.app.core.constants import LIQ_LEVERAGE, POSITION, exchange_mapping
from src.app.core.enums import Leverage, Position
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.schemas.common.base_request import CoinExchangeModel
from src.app.schemas.common.metadata import MetaDataExchanges


def validate_timestamp(timestamp):
    try:
        datetime.fromtimestamp(int(timestamp))
        return True
    except Exception:
        return False


class LiquidationLevelRequest(CoinExchangeModel):
    exchange: str = Field(
        Query(
            ...,
            description="Please enter the valid exchange, you can enter single exchange, All the supported exchanges with their respective coins can be fetched via `/catalog` endpoint.",
        )
    )
    coin: str = Field(
        Query(
            ...,
            description="Please enter the valid coin. All the supported coins with their respective exchanges can be fetched via `/catalog` endpoint.",
        )
    )
    leverage: Leverage = Field(
        Query(
            default=Leverage.All.value,
            description="The leverage level(s) for the liquidation levels.",
        )
    )
    timestamp: Optional[int] = Field(Query(None, description="Please enter a valid timestamp, default will be the current time. (e.g. 1751328000)"))
    position: Position = Field(
        Query(
            default=Position.ALL.value,
            description="The position type for the liquidation levels, only a single value is allowed.",
        )
    )

    @field_validator("leverage")
    def check_leverage(cls, value: str):
        if value == "all":
            return LIQ_LEVERAGE
        leverage_list = [l.lower().strip() for l in value.split(",")]
        for idx, lev in enumerate(leverage_list):
            if lev not in LIQ_LEVERAGE:
                raise_http_exception(status_code=422, error_code="INVALID_INPUT", message=f"{lev} is not a valid leverage. It should be one of {LIQ_LEVERAGE}.")
            else:
                leverage_list[idx] = lev
        return leverage_list

    @field_validator("position")
    def check_position(cls, value: str):
        if value == "all":
            return POSITION
        position_list = [p.lower().strip() for p in value.split(",")]
        for idx, pos in enumerate(position_list):
            if pos not in POSITION:
                raise raise_http_exception(status_code=422, error_code="INVALID_INPUT", message=f"{pos} is not a valid position. It should be one of {POSITION}.")
            else:
                position_list[idx] = pos
        return position_list

    @field_validator("timestamp")
    def check_timestamp(cls, value: int | None, values: ValidationInfo):
        # Convert empty value to the current timestamp
        if value in (None, ""):
            value = int(date_floor(datetime.now(timezone.utc).timestamp(), 2).timestamp()) - 60

        current_time = int(datetime.now(timezone.utc).timestamp())

        if validate_timestamp(value):
            value = int(date_floor(int(value), 1).timestamp())

        # Ensure timestamp is within valid range
        if value > current_time:
            raise raise_http_exception(status_code=422, error_code="INVALID_INPUT", message=f"Timestamp {value} is out of range. It should be within the last from the current time.")

        return value

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class CumulativeLiqLevelRequest(CoinExchangeModel):
    exchange: str = Field(
        Query(
            ...,
            description="Please enter the valid exchange, you can enter single exchange, All the supported exchanges with their respective coins can be fetched via `/catalog` endpoint.",
        )
    )
    coin: str = Field(
        Query(
            ...,
            description="Please enter the valid coin. All the supported coins with their respective exchanges can be fetched via `/catalog` endpoint.",
        )
    )
    leverage: Leverage = Field(
        Query(
            default=Leverage.All.value,
            description="The leverage level(s) for the liquidation levels.",
        )
    )
    timestamp: Optional[int] = Field(Query(None, description="Please enter a valid timestamp, default will be the current time. (e.g. 1751328000)"))
    position: str = Field(Query(default="all", include_in_schema=False))

    @field_validator("position")
    def check_position(cls, value: str):
        if value == "all":
            return POSITION
        position_list = [p.lower().strip() for p in value.split(",")]
        for idx, pos in enumerate(position_list):
            if pos not in POSITION:
                raise raise_http_exception(status_code=422, error_code="INVALID_INPUT", message=f"{pos} is not a valid position. It should be one of {POSITION}.")
            else:
                position_list[idx] = pos
        return position_list

    @field_validator("leverage")
    def check_leverage(cls, value: str):
        if value == "all":
            return LIQ_LEVERAGE
        leverage_list = [l.lower().strip() for l in value.split(",")]
        for idx, lev in enumerate(leverage_list):
            if lev not in LIQ_LEVERAGE:
                raise_http_exception(status_code=422, error_code="INVALID_INPUT", message=f"{lev} is not a valid leverage. It should be one of {LIQ_LEVERAGE}.")
            else:
                leverage_list[idx] = lev
        return leverage_list

    @field_validator("timestamp")
    def check_timestamp(cls, value: int | None, values: ValidationInfo):
        # Convert empty value to the current timestamp
        if value in (None, ""):
            value = int(date_floor(datetime.now(timezone.utc).timestamp(), 2).timestamp()) - 60

        current_time = int(datetime.now(timezone.utc).timestamp())

        if validate_timestamp(value):
            value = int(date_floor(int(value), 1).timestamp())

        # Ensure timestamp is within valid range
        if value > current_time:
            raise raise_http_exception(status_code=422, error_code="INVALID_INPUT", message=f"Timestamp {value} is out of range. It should be within the last from the current time.")

        return value

    model_config = ConfigDict(json_schema_extra={"example": {"exchange": exchange_mapping["binance"], "coin": "BTC", "timeframe": "1m", "limit": 50}})

    pass


class LiquidationLevel(BaseModel):
    timestamp: int
    creationDate: int
    size: float
    price: float
    leverage: str
    side: str
    openDuration: int

    model_config = ConfigDict(
        json_schema_extra={"example": {"timestamp": 1665047820, "creationDate": 1664972100, "size": 5377000, "price": 20705.260499999997, "leverage": "25x", "side": "short", "openDuration": 81600}}
    )


class LiquidationLevelResponse(BaseModel):
    data: list[LiquidationLevel]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "data": [
                    {"timestamp": 1757510040, "creationDate": 1757507400, "size": 267845025.72, "price": 113963.47, "leverage": "high", "side": "short", "openDuration": 44},
                    {"timestamp": 1757509860, "creationDate": 1757079840, "size": 3372666.0, "price": 114700.45944, "leverage": "medium", "side": "short", "openDuration": 7167},
                    {"timestamp": 1757510040, "creationDate": 1757506680, "size": 21140143.41, "price": 116647.9, "leverage": "low", "side": "short", "openDuration": 56},
                ],
                "metadata": {"exchanges": [exchange_mapping["binance"]]},
            }
        }
    )


class CumulativeLiqLevel(BaseModel):
    timestamp: int
    totalLongLiquidationSize: float
    totalLongLiquidationCount: float
    totalShortLiquidationSize: float
    totalShortLiquidationCount: float
    totalSizeLiquidationDelta: float
    totalCountLiquidationDelta: float

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "timestamp": 1665047820,
                "totalLongLiquidationSize": 19172200,
                "totalLongLiquidationCount": 3,
                "totalShortLiquidationSize": 5377000,
                "totalShortLiquidationCount": 1,
                "totalSizeLiquidationDelta": 13795200,
                "totalCountLiquidationDelta": 2,
            }
        }
    )


class CumulativeLiqLevelResponse(BaseModel):
    data: list[CumulativeLiqLevel]
    metadata: MetaDataExchanges

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "data": [
                    {
                        "timestamp": 1665047820,
                        "totalLongLiquidationSize": 19172200,
                        "totalLongLiquidationCount": 3,
                        "totalShortLiquidationSize": 5377000,
                        "totalShortLiquidationCount": 1,
                        "totalSizeLiquidationDelta": 13795200,
                        "totalCountLiquidationDelta": 2,
                    }
                ],
                "metadata": {"exchanges": [exchange_mapping["binance"]]},
            }
        }
    )
