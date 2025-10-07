import aiohttp
from fastapi import BackgroundTasks, HTTPException, Request

from src.app.controllers.tools.position_heatmap.constants import indicator_map, lookback_map
from src.app.core.config import settings
from src.app.core.constants import exchange_mapping
from src.app.core.utilities.catalog_loader import CatalogLoader
from src.app.core.utilities.data_helper import get_symbol
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.logger import logger

OK = 200


async def get_data(request: Request, background_tasks: BackgroundTasks, params):
    try:
        exchange = params.exchange[0]
        graph_type = params.graphType.value if settings.stage == "development" else indicator_map[params.graphType.value]
        lookback = lookback_map[params.lookback.value]
        coin = get_symbol(params.exchange[0], params.coin)
        query_params = {"ticker": coin, "exchange": exchange, "graph_type": graph_type, "lookback": lookback}
        api_name = request.url.path.strip("/").split("/")[1]
        coin_precision = CatalogLoader.get_coin_precision(exchange, params.coin, api_name)
        precision_len = len(coin_precision) - 1

        async with aiohttp.ClientSession() as session, session.get(f"{settings.products_base_url}/position-heatmap/professional-api-v2", params=query_params) as response:
            if response.status != OK:
                raise HTTPException(status_code=response.status, detail="Failed to fetch data from Profiles API")
            res = await response.json()
            data = res["d"]

            z_index = 0
            result = []
            for bucket_index, _ in enumerate(data["bucket_list"]):
                bucket_idx = data["bucket_list"][bucket_index]
                step_value = {
                    "startingPrice": round(bucket_idx, precision_len),
                    "endingPrice": round(bucket_idx + (bucket_idx - data["bucket_list"][bucket_index - 1]), precision_len)
                    if bucket_index == 0
                    else round(data["bucket_list"][bucket_index - 1], precision_len),
                    "size": 0,
                }
                while z_index < len(data["z"]) and data["z"][z_index][0] == bucket_index:
                    step_value["size"] += data["z"][z_index][2]
                    z_index += 1
                result.append(step_value)
        background_tasks.add_task(
            logger,
            request,
            {**params.dict(), "exchange": [exchange_mapping.get(e, e) for e in params.exchange]},
            200,
            "Request successful",
        )
        return {"data": result, "metadata": {"exchanges": [exchange_mapping[params.exchange[0]]]}}

    except HTTPException as e:
        raise e
    except Exception:
        raise raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Internal Server Error")
