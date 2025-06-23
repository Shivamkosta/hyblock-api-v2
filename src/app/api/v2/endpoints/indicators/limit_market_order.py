from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorClient

from src.app.controllers.indicators.limit_market_order import get_data
from src.app.core.database1 import get_db_client
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.limit_market_order import LimitMarketOrderRequest, LimitMarketOrderResponse

# Define route metadata to avoid repetition
route_configs = [
    ("market_order_count", "Get Market Order Count data", LimitMarketOrderResponse, ["buyMarketCount", "sellMarketCount"]),
    ("market_order_avg_size", "Get Market Order Average Size data", LimitMarketOrderResponse, ["buySizeUSD", "sellSizeUSD", "buyMarketCount", "sellMarketCount"]),
    ("limit_order_count", "Get Limit Order Count data", LimitMarketOrderResponse, ["buyLimitCount", "sellLimitCount"]),
    ("limit_order_avg_size", "Get Limit Order Average Size data", LimitMarketOrderResponse, ["buySizeUSD", "sellSizeUSD", "buyLimitCount", "sellLimitCount"]),
]

# Dictionary to store routers
limit_market_routers = {}


def create_router(name: str, summary: str, response_model: LimitMarketOrderRequest, aggregation_fields: list):
    """Create and return an APIRouter with a dynamically generated handler."""
    router = APIRouter()

    @router.get("", status_code=status.HTTP_200_OK, response_model=response_model, summary=summary, response_description="Request was successful")
    async def handler(
        db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
        request: Request,
        background_tasks: BackgroundTasks,
        params: LimitMarketOrderRequest = Depends(get_validator(LimitMarketOrderRequest, is_multi_exchange=True)),
    ):
        try:
            return await get_data(request, params, background_tasks, aggregation_fields, db=db)
        except HTTPException:
            return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Internal Server Error")

    limit_market_routers[name] = router


# Generate routers dynamically
for route in route_configs:
    create_router(*route)
