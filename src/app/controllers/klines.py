import copy
import traceback
from datetime import datetime

from fastapi import BackgroundTasks, HTTPException

from src.app.core.constants import COLLECTION, INTERVALS
from src.app.core.enums import Indicators
from src.app.core.logger import log_error
from src.app.core.utilities.data_helper import (
    find_first_missing_date, merge_db_redis_data, normalize_response, construct_args, get_symbol,
)
from src.app.core.utilities.db_helper import get_db_data
from src.app.core.utilities.redis_helper import get_redis_data, populate_redis


async def get_data(params, background_tasks: BackgroundTasks):
    """
    Fetches trading data from Redis and DB, merges them, and updates Redis in the background.

    Args:
        params: Query parameters containing timeframe, limit, and optional endTime.
        background_tasks (BackgroundTasks): FastAPI background task manager for Redis update.

    Returns:
        Merged data from Redis and DB.
    """
    try:
        field_mapper = {
            'open': ('$first', 0),
            'high': ('$max', 1),
            'low': ('$min', 2),
            'close': ('$last', 3),
        }
        args = construct_args(params, field_mapper, Indicators.TRADE.value)
        args['symbol'] = get_symbol(args['exchange'], params.coin)
        # Attempt to retrieve data from Redis
        redis_data = await get_redis_data(args)

        # Identify the first missing timestamp in Redis data
        db_start_date, idx = find_first_missing_date(redis_data, args['timelist'])

        # Determine how much data needs to be fetched from the DB
        remaining_limit = len(args['timelist']) - idx

        if remaining_limit:
            # Fetch missing data from the database
            db_data = await get_db_data(args, db_start_date, remaining_limit)
            if db_data:
                # Update Redis asynchronously in the background
                background_tasks.add_task(populate_redis, args, copy.deepcopy(db_data))
                # Merge Redis and DB data
                merged_data = normalize_response(merge_db_redis_data(redis_data, db_data))
            else:
                merged_data = normalize_response(redis_data)
        else:
            # If no missing data (means remaining limit is 0), return Redis data immediately
            merged_data = normalize_response(redis_data)

        return merged_data

    except Exception as e:
        # Log error details
        log_error(f'Error occurred: {e}\n{traceback.format_exc()}')
        raise HTTPException(status_code=500, detail='Internal Server Error')
