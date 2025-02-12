from fastapi import BackgroundTasks, Request
import asyncio
import copy
import traceback

from src.app.core.enums import Indicators
from src.app.core.logger import log_error
from src.app.core.utilities.data_helper import construct_args, find_first_missing_date, normalize_response, \
    merge_db_redis_data, aggregate_exchange_nested_data
from src.app.core.utilities.db_helper import get_db_data
from src.app.core.utilities.redis_helper import get_redis_data, populate_redis


async def get_data(request: Request, params, background_tasks: BackgroundTasks, aggregation_fields):
    try:
        print(request.scope['path'])
        quote_field_mapper = {
            "bid": ("$last", 0), "ask": ("$last", 1), "bestBidPrice": ("$last", 2),
            'bestAskPrice': ("$last", 3), 'max': ("$max", 4), 'count': ("$sum", 5),
            'totalSpread': ("$sum", 6)
        }
        depth_outer_fields_mapper = {depth: ("$last", idx) for idx, depth in enumerate(['depth1', 'depth2', 'depth5', 'depth10', 'depth20', 'fullbook'])}
        depth_inner_field_mapper = ['bid', 'ask']
        outer_keys = ['depth', 'quoteLevel']
        args = construct_args(params, {}, Indicators.BID_ASK.value, outer_keys) | {
            "aggregation_fields": aggregation_fields,
            "quote_inner_field_mapper": quote_field_mapper,
            "depth_outer_fields_mapper": depth_outer_fields_mapper,
            "depth_inner_field_mapper": depth_inner_field_mapper
        }

        # Fetch from Redis
        redis_promise = [get_redis_data({**args, "exchange": exchange}) for exchange in params.exchange]
        redis_datas = await asyncio.gather(*redis_promise)

        # fetching the missing data from db
        db_data_promise = []
        for index, redis_data in enumerate(redis_datas):
            args['exchange'] = params.exchange[index]
            db_start_date, idx = find_first_missing_date(redis_data, args['timelist'])
            remaining_limit = len(args['timelist']) - idx
            db_data_promise.append(get_db_data(args, db_start_date, remaining_limit))
        db_datas = await asyncio.gather(*db_data_promise)

        # updating redis with new db data
        for index, db_data in enumerate(db_datas):
            args['exchange'] = params.exchange[index]
            background_tasks.add_task(populate_redis, args, copy.deepcopy(db_data))

        # Merge redis and db data
        merged_data = [normalize_response(merge_db_redis_data(rd, db)) for rd, db in zip(redis_datas, db_datas)]
        return rectify_response(merged_data, ['depth5', 'quoteLevel'], args)

    except Exception as e:
        log_error(f'Error occurred: {e}\n{traceback.format_exc()}')

def rectify_response(exchanges_data, outer_keys, args):
    start_time, end_time, interval = args['startTime'], args['endTime'], args['interval']
    result = []
    pointers = [0] * len(exchanges_data)  # Track current position for each exchange

    while start_time <= end_time:
        # Initialize result data for the current timestamp
        result_data = {'openDate': start_time, 'ask': 0, 'bid': 0}

        for exchange_idx, exchange_data in enumerate(exchanges_data):
            ptr = pointers[exchange_idx]

            # Skip if pointer is out of bounds
            if ptr >= len(exchange_data):
                continue

            entry = exchange_data[ptr]

            # Process entry if timestamp matches
            if entry['openDate'] == start_time:
                first_depth_outer_data = entry.get(outer_keys[0], {'ask': 0, 'bid': 0})
                second_depth_outer_data = entry.get(outer_keys[1], {'ask': 0, 'bid': 0})
                result_data['bid'] += abs((first_depth_outer_data.get('bid') - second_depth_outer_data.get('bid')))
                result_data['ask'] += abs((first_depth_outer_data.get('ask') - second_depth_outer_data.get('ask')))

                # Move pointer forward
                pointers[exchange_idx] += 1

        result.append(result_data)
        start_time += interval
    return result