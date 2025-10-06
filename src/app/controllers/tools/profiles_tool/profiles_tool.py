import aiohttp
from fastapi import BackgroundTasks, HTTPException, Request

from src.app.core.config import settings
from src.app.core.constants import exchange_mapping
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.logger import logger
from src.app.core.utilities.time_helper import convert_to_unix_seconds

OK = 200


async def get_data(request: Request, background_tasks: BackgroundTasks, params):
    try:
        indicator_map = {
            "buySell": "buySell",
            "volume": "volume",
            "volumeDelta": "volumeDelta",
            "liquidations": "liquidation",
            "liquidationDelta": "liquidationDelta",
            "netLongs": "netLongs",
            "netShorts": "netShorts",
            "netLongShortDelta": "netLongShortDelta",
            "openInterestDelta": "oiDelta",
            "openPositions": "oiDeltaOpen",
        }
        coin = params.coin
        exchange = params.exchange
        lookback = params.lookback.value
        profile_type = indicator_map[params.profileType.value]
        precision = params.precision.value

        precision_value = int(precision)
        query_params = {"coin": coin, "lookback": lookback, "exchange": exchange, "profileType": profile_type, "precision": str(precision_value - 1) if precision_value > 0 else "noPrecision"}

        async with aiohttp.ClientSession() as session, session.get(f"{settings.products_base_url}/oiprofile/v2/professional-api-v2", params=query_params) as response:
            if response.status != OK:
                raise HTTPException(status_code=response.status, detail="Failed to fetch data from Profiles API")
            data = await response.json()
        try:
            traces = data["data"]["traces"]
            trace_data = traces[0]
            if not trace_data["price"]:
                return {
                    "data": {
                        "currentPrice": 0.0,
                        "startDate": convert_to_unix_seconds(data["data"]["startDate"]),
                        "endDate": convert_to_unix_seconds(data["data"]["lastUpdated"]),
                        "data": [],
                        "metadata": {"exchanges": [exchange_mapping["binance"]] if params.exchange[0] == "binance" else params.exchange},
                    }
                }
            x_list = trace_data["x"]
            y_list = trace_data["y"]
            price = trace_data["price"]
        except (KeyError, IndexError):
            raise HTTPException(status_code=502, detail="Invalid response structure from Profiles API")

        if profile_type in ["buySell", "liquidation"]:
            y2_list = trace_data["y2"]
            price_size_list = [{"price": x, "size": y, "size1": y2} for x, y, y2 in zip(x_list, y_list, y2_list)]
        else:
            price_size_list = [{"price": x, "size": y} for x, y in zip(x_list, y_list)]

        background_tasks.add_task(
            logger,
            request,
            {**params.dict(), "exchange": [exchange_mapping.get(e, e) for e in params.exchange]},
            200,
            "Request successful",
        )
        return {
            "data": {
                "currentPrice": price,
                "startDate": convert_to_unix_seconds(data["data"]["startDate"]),
                "endDate": convert_to_unix_seconds(data["data"]["lastUpdated"]),
                "data": price_size_list,
                "metadata": {"exchanges": [exchange_mapping[params.exchange[0]]]},
            }
        }

    except HTTPException as e:
        raise e
    except Exception:
        raise raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Internal Server Error")
