from datetime import datetime, timezone

from dateutil.parser import isoparse

from src.app.core.constants import INTERVALS
from src.app.core.logger import log_error


def get_time_list(args):
    return [int(startTime) for startTime in range(args["startTime"], args["endTime"] + 1, args["interval"])]


def get_utc_date(date_in_second=None) -> datetime:
    if date_in_second:
        return datetime.fromtimestamp(date_in_second, tz=timezone.utc)
    return datetime.now(timezone.utc)


def str_to_datetime(str_date: str) -> datetime:
    try:
        if isinstance(str_date, datetime):
            return str_date
        dt = isoparse(str_date)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except Exception as e:
        log_error(f"Error in string to datetime parsing: {e}")


def get_utc_timestamp(date=None) -> int:
    if date:
        if isinstance(date, str):
            date = datetime.strptime(date, "%Y-%m-%d %H:%M:%S")
            date = date.replace(tzinfo=timezone.utc)
        return int(date.timestamp())

    return int(datetime.now(timezone.utc).timestamp())


def round_up_timestamp(timestamp_in_second=None, timeframe="1m") -> int:
    if not timestamp_in_second:
        current_timestamp = get_utc_date().replace(second=0, microsecond=0).timestamp()
        return int(current_timestamp + (current_timestamp % INTERVALS[timeframe]))
    return int(timestamp_in_second + (timestamp_in_second % INTERVALS[timeframe]))


def round_down_timestamp(timestamp_in_second=None, timeframe="1m") -> int:
    if not timestamp_in_second:
        current_timestamp = get_utc_date().replace(second=0, microsecond=0).timestamp()
        return int(current_timestamp - (current_timestamp % INTERVALS[timeframe]))
    return int(timestamp_in_second - (timestamp_in_second % INTERVALS[timeframe]))
