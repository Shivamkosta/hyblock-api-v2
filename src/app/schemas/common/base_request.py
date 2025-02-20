from typing import Optional, List

from fastapi import Query, HTTPException
from pydantic import BaseModel, field_validator, model_validator, Field

from src.app.core.constants import INTERVALS, DATA_LIMIT_DAYS
from src.app.core.enums import Interval, Limit
from src.app.core.utilities.time_helper import  round_down_timestamp

MAX_YEARS = 3
MAX_SECONDS = MAX_YEARS * 365 * 24 * 60 * 60  # 3 years in seconds


class BaseRequestModel(BaseModel):
    coin: str = Query(..., description="Please enter the valid coin. All the supported coins with their respective exchanges can be fetched via “/catalog” endpoint.")
    timeframe: Interval = Query(..., description="Please select the timeframe (e.g. 1m, 5m, 15m, 1h, 4h, 1d).")
    exchange: str = Query("",
                          description="<small>Please enter the valid exchange, you can enter single exchange, All the supported exchanges with their respective coins can be fetched via “/catalog” endpoint.</small>")
    limit: Optional[Limit] = Query(Limit.FIFTY.value, description="Please select the limit size.")
    startTime: Optional[int] = Query(None, description="Please enter the valid startTime.If you do not enter any startTime the default will be the current time (e.g. 1661236020).")
    endTime: Optional[int] = Query(None, description="Please enter the valid startTime.If you do not enter any startTime the default will be the current time (e.g. 1661236035).")

    @classmethod
    @field_validator('limit')
    def check_limit(cls, value):
        if value not in Limit:
            raise HTTPException(status_code=422, detail=f"Limit must be one of {list(Limit)}.")
        return value.value

    @classmethod
    @field_validator('timeframe')
    def check_timeframe(cls, value):
        if value not in Interval:
            raise HTTPException(status_code=422, detail=f"Timeframe must be one of {list(Interval)}.")
        return value.value

    @model_validator(mode='before')
    def validate_and_calculate_times(cls, values):
        timeframe = values.get("timeframe", Interval.ONE_MINUTE)
        limit = values.get("limit", Limit.FIFTY.value)
        offset = INTERVALS.get(timeframe.value, 60)
        start_time = values.get("startTime")
        end_time = values.get("endTime")
        current_timestamp = round_down_timestamp(timeframe=timeframe.value) - INTERVALS[timeframe.value]

        if start_time and start_time > current_timestamp:
            raise HTTPException(status_code=422, detail='startTime should not be a future date.')

        if start_time and end_time and end_time < start_time:
            raise HTTPException(status_code=422, detail='startTime should not be a greater than endTime.')

        # 1. If both startTime and endTime are missing → Calculate both
        if not start_time and not end_time:
            end_time = current_timestamp
            start_time = end_time - ((limit - 1) * offset)

        # 2. If startTime is given but endTime is missing → Calculate endTime
        elif start_time and not end_time:
            start_time = round_down_timestamp(timestamp_in_second=start_time, timeframe=timeframe.value)
            end_time = start_time + ((limit - 1) * offset)

        # 3. If endTime is given but startTime is missing → Calculate startTime
        elif not start_time and end_time:
            end_time = round_down_timestamp(timestamp_in_second=end_time, timeframe=timeframe.value)
            start_time = end_time - ((limit - 1) * offset)

        # 4. If both startTime and endTime are provided → Adjust endTime if needed
        elif start_time and end_time:
            start_time = round_down_timestamp(timestamp_in_second=start_time, timeframe=timeframe.value)
            max_end_time = start_time + ((limit - 1) * offset)
            if end_time > max_end_time:
                end_time = max_end_time
            else:
                end_time = round_down_timestamp(timestamp_in_second=end_time, timeframe=timeframe.value)
        return {**values, "startTime": start_time, "endTime": end_time}

    class Config:
        min_ancestry_length = 1
        ancestry_strip_whitespace = True
