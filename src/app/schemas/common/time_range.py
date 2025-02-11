from typing import Optional
from pydantic import BaseModel, field_validator, PydanticUserError
from src.app.core.constants import INTERVALS
from src.app.core.enums import Limit, IntervalEnum
from src.app.core.utilities.time_helper import get_utc_timestamp
from datetime import datetime

MAX_YEARS = 3
MAX_SECONDS = MAX_YEARS * 365 * 24 * 60 * 60  # 3 years in seconds
DEFAULT_LIMIT = 50
DEFAULT_TIMEFRAME = IntervalEnum.ONE_MINUTE  # Default to `IntervalEnum.ONE_MINUTE`, not a string

class TimeRangeModel(BaseModel):
    startTime: Optional[int] = 0 # Unix timestamp in seconds
    endTime: Optional[int] = int(get_utc_timestamp())    # Unix timestamp in seconds
    limit: Optional[Limit] = Limit.FIFTY
    timeframe: IntervalEnum = DEFAULT_TIMEFRAME

    @field_validator('limit')
    def check_limit(cls, value):
        if value not in Limit:
            raise ValueError(f"Limit must be one of {list(Limit)}.")
        return value

    @staticmethod
    def calculate_timeframe_offset(timeframe: IntervalEnum) -> int:
        """Calculate the number of seconds in the given timeframe."""
        return INTERVALS.get(timeframe.value, 60)  # Default to 1-minute if timeframe is unknown

    @staticmethod
    def round_to_timeframe_boundary(current_time: int, timeframe: IntervalEnum) -> int:
        """Round the current time to the nearest timeframe boundary."""
        offset = TimeRangeModel.calculate_timeframe_offset(timeframe)
        return current_time - (current_time % offset)

    @field_validator('startTime', 'endTime')
    def validate_and_calculate_times(cls, value, values):
        print('============>', value, values)
        """Validate and calculate startTime or endTime based on the provided rules."""
        current_timestamp = int(get_utc_timestamp())
        max_timestamp = current_timestamp - MAX_SECONDS
        # Validate the timestamp value
        if value is not None:
            if value > current_timestamp:
                raise ValueError(f"{values.field_name} cannot be in the future.")
            if value < max_timestamp:
                raise ValueError(f"{values.field_name} cannot be older than {MAX_YEARS} years ago.")
        return value
        #
        # # Handle different cases for startTime and endTime
        # if field.name == 'startTime':
        #     if value is not None:
        #         return value
        #     elif 'endTime' in values and values['endTime'] is not None:
        #         return values['endTime'] - (limit * offset)
        #     else:
        #         # Calculate endTime based on current time and timeframe
        #         rounded_end_time = cls.round_to_timeframe_boundary(current_timestamp, timeframe)
        #         return rounded_end_time - (limit * offset)
        #
        # elif field.name == 'endTime':
        #     if value is not None:
        #         return value
        #     elif 'startTime' in values and values['startTime'] is not None:
        #         return values['startTime'] + (limit * offset)
        #     else:
        #         # Calculate endTime based on current time and timeframe
        #         return cls.round_to_timeframe_boundary(current_timestamp, timeframe)

        return value  # Fallback (should not reach here)
