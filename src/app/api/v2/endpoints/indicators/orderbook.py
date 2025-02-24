from typing import List, Type

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.orderbook import get_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.orderbook import (
    BidAskSpreadRequest,
    OBAsksIncreaseDecreaseResponse,
    OBBidAskDeltaResponse,
    OBBidAskRatioDiffResponse,
    OBBidAskRatioResponse,
    OBBidAskResponse,
    OBBidAskSpreadResponse,
    OBBidsIncreaseDecreaseResponse,
    OBCombinedBookResponse,
    OBRequest,
)

# Define route metadata to avoid repetition
route_configs = [
    ("bid_ask", "Get Bid Ask data", OBBidAskResponse, ["bid", "ask"]),
    ("bid_ask_ratio", "Get Bid Ask Ratio data", OBBidAskRatioResponse, ["bid", "ask"]),
    ("bid_ask_delta", "Get Bid Ask Delta data", OBBidAskDeltaResponse, ["bid", "ask"]),
    (
        "bid_ask_ratio_diff",
        "Get Bid Ask Ratio Diff data",
        OBBidAskRatioDiffResponse,
        ["bid", "ask"],
    ),
    ("combined_book", "Get Combined Book data", OBCombinedBookResponse, ["bid", "ask"]),
    (
        "asks_increase_decrease",
        "Get Asks Increase Decrease data",
        OBAsksIncreaseDecreaseResponse,
        ["ask", "bid"],
    ),
    (
        "bids_increase_decrease",
        "Get Bids Increase Decrease data",
        OBBidsIncreaseDecreaseResponse,
        ["ask", "bid"],
    ),
]

# Dictionary to store routers
routers = {}


def create_router(
    name: str,
    summary: str,
    response_model: Type,
    aggregation_fields: list,
):
    """Create and return an APIRouter with a dynamically generated handler."""
    router = APIRouter()

    @router.get(
        "",
        status_code=status.HTTP_200_OK,
        response_model=List[response_model],
        summary=summary,
        response_description="Request was successful",
    )
    async def handler(
        request: Request,
        background_tasks: BackgroundTasks,
        params: OBRequest = Depends(get_validator(OBRequest, is_multi_exchange=True)),
    ):
        try:
            return await get_data(request, params, background_tasks, aggregation_fields)
        except HTTPException:
            raise_http_exception(
                status_code=400,
                error_code="INTERNAL_SERVER_ERROR",
                message="Internal Server Error",
            )

    routers[name] = router


# Generate routers dynamically
for route in route_configs:
    create_router(*route)

# Special case for bid_ask_spread (uses BidAskSpreadRequest)
bid_ask_spread_router = APIRouter()


@bid_ask_spread_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[OBBidAskSpreadResponse],
    summary="Get Bid Ask Spread data",
    response_description="Request was successful",
)
async def bid_ask_spread_handler(
    request: Request,
    background_tasks: BackgroundTasks,
    params: BidAskSpreadRequest = Depends(
        get_validator(BidAskSpreadRequest, is_multi_exchange=True)
    ),
):
    try:
        return await get_data(
            request,
            params,
            background_tasks,
            aggregation_fields=["max", "total", "count"],
        )
    except HTTPException:
        raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Internal Server Error",
        )


routers["bid_ask_spread"] = bid_ask_spread_router
