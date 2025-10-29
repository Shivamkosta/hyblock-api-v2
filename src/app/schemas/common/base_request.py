import re
from typing import Optional

from fastapi import Query
from pydantic import BaseModel, Field, model_validator
from pydantic.json_schema import SkipJsonSchema

from src.app.core.constants import INTERVALS, exchange_mapping
from src.app.core.enums import AdvanceFilter, AdvanceFilterWithoutAnchor, AdvanceFilterWithoutNormalize, Interval, Limit, Normalize, SortType
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.time_helper import round_down_timestamp


def get_pattern_of_exchanges(exchanges: str) -> str:
    for name, pattern in exchange_mapping.items():
        exchanges = re.sub(rf"\b{pattern}\b", name, exchanges)  # name: binance, pattern: binance_perp_stable
    return exchanges


class CoinExchangeModel(BaseModel):
    coin: str = Field(Query(..., description="Please enter the valid coin. All the supported coins with their respective exchanges can be fetched via `/catalog` endpoint."))
    exchange: str = Field(
        Query(
            default="",
            description="Please enter the valid exchange, you can enter single or multiple exchange with comma separated. All the supported exchanges with their respective coins can be fetched via `/catalog` endpoint.",
        )
    )

    @model_validator(mode="before")
    def validate_coin_exchange(cls, values):
        exchanges = values.get("exchange", "").strip().lower()
        if exchanges in exchange_mapping:
            return raise_http_exception(
                status_code=422,
                error_code="INVALID_INPUT",
                message=f"Invalid exchange {exchanges}",
            )
        exchanges = get_pattern_of_exchanges(exchanges)
        exchange_list = [exchange.strip() for exchange in exchanges.split(",") if exchange.strip()]

        # Check for duplicates
        if len(exchange_list) != len(set(exchange_list)):
            return raise_http_exception(
                status_code=422,
                error_code="INVALID_INPUT",
                message="Duplicate exchanges are not allowed.",
            )

        return {**values, "coin": values.get("coin", "").strip().lower(), "exchange": exchanges}


class NormalizeModel(BaseModel):
    normalize: Normalize = Field(
        Query(
            Normalize.FALSE.value,
            description="Controls normalization of the indicator value.\n\n"
            "- `true`: Normalize using the coin's own historical min/max with the formula `(value - min) / (max - min)`.\n"
            "- `false`: Use the precomputed market-level value of the indicator without applying any normalization.\n",
        )
    )

    @model_validator(mode="after")
    def normalize_fields(cls, values):
        norm = values.normalize.value.strip().lower()
        if norm not in {Normalize.TRUE.value, Normalize.FALSE.value}:
            raise raise_http_exception(
                status_code=422,
                error_code="INVALID_INPUT",
                message="`normalize` must be either 'true' or 'false'",
            )
        values.normalize = norm
        return values


class AdvanceFilterWithoutAnchorModel(BaseModel):
    advanceFilter: AdvanceFilterWithoutAnchor | SkipJsonSchema[None] = Field(
        Query(
            default=...,
            description=(
                "Select an advanced filter option. <br> "
                "`normalize` Scales the series to a 0–100 range per selection.. <br> "
                "If default is `none`, no advanced filter is applied and operations are "
                "performed directly on raw market values."
            ),
        )
    )

    @model_validator(mode="before")
    def advance_filter(cls, values: dict):
        raw = values.get("advanceFilter").value
        if raw is None:
            return values
        advance_filter_value = raw.value if hasattr(raw, "value") else str(raw)
        norm = advance_filter_value.strip().lower()
        allowed = {
            AdvanceFilterWithoutAnchor.NONE.value,
            AdvanceFilterWithoutAnchor.NORMALIZE.value,
        }
        if norm not in allowed:
            raise raise_http_exception(
                status_code=422,
                error_code="INVALID_INPUT",
                message=f"`advanceFilter` must be either {allowed} ",
            )

        values["advanceFilter"] = norm
        return values


class AdvanceFilterWithoutNormalizeModel(BaseModel):
    advanceFilter: AdvanceFilterWithoutNormalize | SkipJsonSchema[None] = Field(
        Query(
            default=...,
            description=(
                "Select an advanced filter option. <br> "
                "`anchor_1h` Computes anchored indicators with a 1-hour anchor window. <br> "
                "`anchor_4h` Computes anchored indicators with a 4-hour anchor window. <br>"
                "`anchor_1d` Computes anchored indicators with a 1-day anchor window. <br>"
                "If default is `none`, no advanced filter is applied and operations are "
                "performed directly on raw market values."
            ),
        )
    )

    @model_validator(mode="before")
    def advance_filter(cls, values: dict):
        raw = values.get("advanceFilter")
        if raw is None:
            return values
        advance_filter_value = raw.value if hasattr(raw, "value") else str(raw)
        norm = str(advance_filter_value).strip().lower()
        allowed = {
            AdvanceFilterWithoutNormalize.NONE.value,
            AdvanceFilterWithoutNormalize.ANCHOR_1H.value,
            AdvanceFilterWithoutNormalize.ANCHOR_4H.value,
            AdvanceFilterWithoutNormalize.ANCHOR_1D.value,
        }
        if norm not in allowed:
            raise raise_http_exception(
                status_code=422,
                error_code="INVALID_INPUT",
                message=(
                    "`advanceFilter` must be either "
                    f"{AdvanceFilterWithoutNormalize.NONE.value}, "
                    f"{AdvanceFilterWithoutNormalize.ANCHOR_1H.value}, "
                    f"{AdvanceFilterWithoutNormalize.ANCHOR_4H.value} or "
                    f"{AdvanceFilterWithoutNormalize.ANCHOR_1D.value}"
                ),
            )
        values["advanceFilter"] = norm
        return values


class AdvanceFilterModel(BaseModel):
    advanceFilter: AdvanceFilter | SkipJsonSchema[None] = Field(
        Query(
            default=...,
            description=(
                "Select an advanced filter option. <br> "
                "`normalize` Scales the series to a 0–100 range per selection.. <br> "
                "`anchor_1h` Computes anchored indicators with a 1-hour anchor window. <br> "
                "`anchor_4h` Computes anchored indicators with a 4-hour anchor window. <br>"
                "`anchor_1d` Computes anchored indicators with a 1-day anchor window. <br>"
                "If default is `none`, no advanced filter is applied and operations are "
                "performed directly on raw market values."
            ),
        )
    )

    @model_validator(mode="before")
    def advance_filter(cls, values):
        advance_filter = values.get("advanceFilter").value
        if not advance_filter:
            return values

        norm = str(advance_filter).strip().lower()

        allowed = {
            AdvanceFilter.NONE.value,
            AdvanceFilter.NORMALIZE.value,
            AdvanceFilter.ANCHOR_1H.value,
            AdvanceFilter.ANCHOR_4H.value,
            AdvanceFilter.ANCHOR_1D.value,
        }
        if norm not in allowed:
            raise raise_http_exception(
                status_code=422,
                error_code="INVALID_INPUT",
                message=(f"`advanceFilter` must be one of: {', '.join(allowed)}"),
            )

        values["advanceFilter"] = norm
        return values


class CommonRequestModel(BaseModel):
    timeframe: Interval = Field(
        Query(..., description="Please select the timeframe: <br> `1m`: `1 minute` <br> `5m`: `5 minutes` <br> `15m`: `15 minutes` <br> `1h`: `1 hour` <br> `4h`: `4 hours` <br> `1d`: `1 day`")
    )
    limit: Limit = Field(Query(Limit.FIFTY.value, description="Please select the limit size."))
    startTime: Optional[int] = Field(Query(None, description="Please enter the valid startTime. If you do not enter any startTime, the default will be the current time (e.g. 1748736000)."))
    endTime: Optional[int] = Field(Query(None, description="Please enter the valid endTime. If you do not enter any endTime, the default will be the current time (e.g. 1751328000)."))
    sort: SortType = Field(Query(SortType.ASC.value, description="If `desc`, will sort results newest first. <br> `asc`: `ascending order` <br> `desc`: `descending order`"))

    @model_validator(mode="before")
    def validate_and_calculate_times(cls, values):
        timeframe = values.get("timeframe", Interval.ONE_MINUTE)
        limit = values.get("limit", Limit.FIFTY.value)
        offset = INTERVALS.get(timeframe.value, 60)
        start_time = values.get("startTime")
        end_time = values.get("endTime")
        current_timestamp = round_down_timestamp(timeframe=timeframe.value)

        if start_time and start_time > current_timestamp:
            raise_http_exception(
                status_code=422,
                error_code="INVALID_INPUT",
                message="startTime should not be a future date.",
            )

        if start_time and end_time and end_time < start_time:
            raise_http_exception(status_code=422, error_code="INVALID_INPUT", message="startTime should not be greater than endTime.")

        if not start_time and not end_time:
            end_time = current_timestamp
            start_time = end_time - ((limit - 1) * offset) - offset

        elif start_time and not end_time:
            start_time = round_down_timestamp(timestamp_in_second=start_time, timeframe=timeframe.value)
            end_time = start_time + ((limit - 1) * offset)

        elif not start_time and end_time:
            end_time = round_down_timestamp(timestamp_in_second=end_time, timeframe=timeframe.value)
            start_time = end_time - ((limit - 1) * offset)

        elif start_time and end_time:
            start_time = round_down_timestamp(start_time, timeframe.value)
            max_end_time = start_time + ((limit - 1) * offset)
            end_time = max_end_time if end_time > max_end_time else round_down_timestamp(timestamp_in_second=end_time, timeframe=timeframe.value)

        return {
            **values,
            "startTime": start_time,
            "endTime": end_time,
        }


class BaseRequestModel(CommonRequestModel, CoinExchangeModel):
    class Config:
        min_ancestry_length = 1
        ancestry_strip_whitespace = True
