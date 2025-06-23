from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorClient

from src.app.controllers.indicators.orderbook import get_data
from src.app.core.database1 import get_db_client
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.orderbook import (
    AsksIncreaseDecreaseResponse,
    BidAskDeltaResponse,
    BidAskRatioDiffResponse,
    BidAskRatioResponse,
    BidAskResponse,
    BidAskSpreadRequest,
    BidAskSpreadResponse,
    BidsIncreaseDecreaseResponse,
    CombinedBookResponse,
    OBRequest,
)

# Define route metadata to avoid repetition except bid ask spread
route_configs = [
    ("bid_ask", "Get Bid Ask data", BidAskResponse, ["bid", "ask"]),
    ("bid_ask_ratio", "Get Bid Ask Ratio data", BidAskRatioResponse, ["bid", "ask"]),
    ("bid_ask_delta", "Get Bid Ask Delta data", BidAskDeltaResponse, ["bid", "ask"]),
    ("bid_ask_ratio_diff", "Get Bid Ask Ratio Diff data", BidAskRatioDiffResponse, ["bid", "ask"]),
    ("combined_book", "Get Combined Book data", CombinedBookResponse, ["bid", "ask"]),
    ("asks_increase_decrease", "Get Asks Increase Decrease data", AsksIncreaseDecreaseResponse, ["ask", "bid"]),
    ("bids_increase_decrease", "Get Bids Increase Decrease data", BidsIncreaseDecreaseResponse, ["ask", "bid"]),
]

# Dictionary to store routers
routers = {}


def create_router(name: str, summary: str, response_model: type(OBRequest), aggregation_fields: list):
    """Create and return an APIRouter with a dynamically generated handler."""
    router = APIRouter()

    @router.get("", status_code=status.HTTP_200_OK, response_model=response_model, summary=summary, response_description="Request was successful")
    async def handler(
        db: Annotated[AsyncIOMotorClient, Depends(get_db_client)], request: Request, background_tasks: BackgroundTasks, params: OBRequest = Depends(get_validator(OBRequest, is_multi_exchange=True))
    ):
        try:
            return await get_data(request, params, background_tasks, aggregation_fields, db=db)
        except HTTPException:
            return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Internal Server Error")

    routers[name] = router


# Generate routers dynamically
for route in route_configs:
    create_router(*route)

# Special case for bid_ask_spread (uses BidAskSpreadRequest)
bid_ask_spread_router = APIRouter()


@bid_ask_spread_router.get("", status_code=status.HTTP_200_OK, response_model=BidAskSpreadResponse, summary="Get Bid Ask Spread data", response_description="Request was successful")
async def bid_ask_spread_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: BidAskSpreadRequest = Depends(get_validator(BidAskSpreadRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields=["max", "total", "count"], db=db)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Internal Server Error")


routers["bid_ask_spread"] = bid_ask_spread_router
