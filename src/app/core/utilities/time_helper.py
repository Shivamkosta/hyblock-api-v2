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


def convert_to_unix_seconds(date_str: str) -> int:
    """
    Converts a date string in the format '11 Jul 2025 09:45 (UTC)'
    to a Unix timestamp in seconds.

    Args:
        date_str (str): Date string to convert.

    Returns:
        int: Unix timestamp in seconds.
    """
    try:
        clean_str = date_str.replace(" (UTC)", "")
        dt = datetime.strptime(clean_str, "%d %b %Y %H:%M")
        dt = dt.replace(tzinfo=timezone.utc)
        return int(dt.timestamp())
    except ValueError as e:
        raise ValueError(f"Invalid date format: {date_str}. Expected 'dd Mon yyyy HH:MM (UTC)'.") from e
