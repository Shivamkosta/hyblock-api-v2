import aiohttp
from fastapi import HTTPException

from src.app.core.config import settings
from src.app.core.utilities.data_helper import get_symbol

OK = 200


async def get_data(params):
    # try:
    exchange = params.exchange[0]
    graph_type = params.graphType
    lookback = params.lookback.value
    coin = get_symbol(params.exchange[0], params.coin)
    query_params = {"ticker": coin, "exchange": exchange, "graph_type": graph_type, "lookback": lookback}

    async with aiohttp.ClientSession() as session, session.get(f"{settings.products_base_url}/position-heatmap/professional-api-v2", params=query_params) as response:
        if response.status != OK:
            raise HTTPException(status_code=response.status, detail="Failed to fetch data from Profiles API")
        data = await response.json()

    return {"data": [data], "metadata": {"exchanges": ["binancestable"]}}


# except HTTPException as e:
#     raise e
# except Exception:
#     raise raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Internal Server Error")
