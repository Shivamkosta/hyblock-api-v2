import asyncio
import copy
from fastapi import BackgroundTasks, Request
import traceback
from src.app.core.enums import Indicators
from src.app.core.logger import log_error
from src.app.core.utilities.data_helper import find_first_missing_date, construct_args, merge_db_redis_data, \
    normalize_response, aggregate_exchange_nested_data, get_symbol
from src.app.core.utilities.db_helper import get_db_data
from src.app.core.utilities.redis_helper import get_redis_data, populate_redis


async def get_data(params, background_tasks: BackgroundTasks, aggregation_fields):
    try:
        field_mapper = {"buyVolume": ("$sum", 0), "sellVolume": ("$sum", 1)}
        outer_keys = ['all', '0To100', '100To1k', '1kTo10k', '10kTo100k', '100kTo1M', '1MTo10M', '10MPlus']
        args = construct_args(params, field_mapper, Indicators.GLB_CVD.value, outer_keys) | {
            "aggregation_fields": aggregation_fields}
        # Fetch from Redis
        redis_promise = [get_redis_data({**args, "exchange": exchange, 'coin': get_symbol(exchange, params.coin)}) for exchange in args['exchanges']]
        redis_datas = await asyncio.gather(*redis_promise)

        # fetching the missing data from db
        db_data_promise = []
        for index, redis_data in enumerate(redis_datas):
            args['exchange'] = args['exchanges'][index]
            args['symbol'] = get_symbol(params.exchange[index], params.coin)
            db_start_date, idx = find_first_missing_date(redis_data, args['timelist'])
            remaining_limit = len(args['timelist']) - idx
            db_data_promise.append(get_db_data(args, db_start_date, remaining_limit))
        db_datas = await asyncio.gather(*db_data_promise)

        # updating redis with new db data
        for index, db_data in enumerate(db_datas):
            background_tasks.add_task(populate_redis, args, copy.deepcopy(db_data))

        # Merge and aggregate data
        merged_data = [normalize_response(merge_db_redis_data(rd, db)) for rd, db in zip(redis_datas, db_datas)]

        return aggregate_exchange_nested_data(merged_data, outer_keys, args)

    except Exception as e:
        log_error(f'Error occurred: {e}\n{traceback.format_exc()}')