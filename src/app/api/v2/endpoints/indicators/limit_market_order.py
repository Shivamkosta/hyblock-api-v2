from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.indicators.limit_market_order import get_data
from src.app.core.resource import Resources, get_resources
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.limit_market_order import LimitMarketOrderRequest, LimitOrderAverageSizeResponse, LimitOrderCountResponse, MarketOrderAverageSizeResponse, MarketOrderCountResponse

# Define route metadata to avoid repetition
route_configs = [
    (
        "market_order_count",
        "Market Order Count",
        MarketOrderCountResponse,
        ["buyMarketCount", "sellMarketCount"],
        "This indicator measures the count (number) of market orders executed for a specific ticker within a set time period, providing insights into aggressive buying or selling pressure.",
    ),
    (
        "market_order_avg_size",
        "Market Order Average Size",
        MarketOrderAverageSizeResponse,
        ["buySizeUSD", "sellSizeUSD", "buyMarketCount", "sellMarketCount"],
        "This metric calculates the average size of market orders for a given ticker over a specified time period or candle, providing insight into typical market order size during that interval.",
    ),
    (
        "limit_order_count",
        "Limit Order Count",
        LimitOrderCountResponse,
        ["buyLimitCount", "sellLimitCount"],
        "This indicator measures the count (number) of limit orders executed for a specific ticker within a set time period, providing insights into passive buying or selling pressure.",
    ),
    (
        "limit_order_avg_size",
        "Limit Order Average Size",
        LimitOrderAverageSizeResponse,
        ["buySizeUSD", "sellSizeUSD", "buyLimitCount", "sellLimitCount"],
        "This metric calculates the average size of limit orders for a given ticker over a specified time period or candle, providing insight into typical limit order size during that interval.",
    ),
]

# Dictionary to store routers
limit_market_routers = {}


def create_router(name: str, summary: str, response_model: LimitMarketOrderRequest, aggregation_fields: list, description: str):
    """Create and return an APIRouter with a dynamically generated handler."""
    router = APIRouter()

    @router.get(
        "",
        status_code=status.HTTP_200_OK,
        response_model=response_model,
        summary=summary,
        description=description,
        response_description="Request was successful",
    )
    async def handler(
        resources: Annotated[Resources, Depends(get_resources)],
        request: Request,
        background_tasks: BackgroundTasks,
        params: LimitMarketOrderRequest = Depends(get_validator(LimitMarketOrderRequest, is_multi_exchange=True)),
    ):
        try:
            return await get_data(request, params, background_tasks, aggregation_fields, resources)
        except HTTPException:
            return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Internal Server Error")

    limit_market_routers[name] = router


# Generate routers dynamically
for route in route_configs:
    create_router(*route)
