from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.indicators.global_orderbook import get_data
from src.app.core.resource import Resources, get_resources
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.global_orderbook import GlobalBidAskRatioResponse, GlobalBidAskResponse, GlobalOrderbookRequest

global_bid_ask_router = APIRouter()


@global_bid_ask_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=GlobalBidAskResponse,
    summary="Global Bid Ask",
    description="Returns aggregated bid and ask volume across all/selected exchanges.",
    response_description="Request was successful",
)
async def global_bid_ask_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: GlobalOrderbookRequest = Depends(get_validator(GlobalOrderbookRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields=["ask", "bid"], resources=resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


global_bid_ask_ratio_router = APIRouter()


@global_bid_ask_ratio_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=GlobalBidAskRatioResponse,
    summary="Global Bid Ask Ratio",
    description="Returns the ratio of total bid volume to ask volume across all/selected exchanges.",
    response_description="Request was successful",
)
async def global_bid_ask_ratio_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: GlobalOrderbookRequest = Depends(get_validator(GlobalOrderbookRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields=["ask", "bid"], resources=resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
