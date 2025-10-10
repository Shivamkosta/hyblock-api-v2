from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.indicators.global_orderbook import get_data
from src.app.core.resource import Resources, get_resources
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.global_orderbook import (
    GlobalAsksIncreaseDecreaseResponse,
    GlobalBidAskDeltaResponse,
    GlobalBidAskRatioIncreaseDecreaseResponse,
    GlobalBidAskRatioResponse,
    GlobalBidAskResponse,
    GlobalBidsIncreaseDecreaseResponse,
    GlobalCombinedBookResponse,
    GlobalOrderbookRequest,
)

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


global_bid_ask_delta_router = APIRouter()


@global_bid_ask_delta_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=GlobalBidAskDeltaResponse,
    summary="Global Bid Ask Delta",
    description="Returns the difference (delta) between total bid and ask volumes across all/selected exchanges.",
    response_description="Request was successful",
)
async def global_bid_ask_delta_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: GlobalOrderbookRequest = Depends(get_validator(GlobalOrderbookRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields=["ask", "bid"], resources=resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


global_bid_ask_ratio_diff_router = APIRouter()


@global_bid_ask_ratio_diff_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=GlobalBidAskRatioIncreaseDecreaseResponse,
    summary="Global Bid Ask Ratio Increase Decrease",
    description="Returns the change in bid-ask ratio for each candle (data point) compared to its previous candle, based on the selected timeframe. This helps track momentum shifts and market sentiment changes over time across all or selected exchanges. (e.g., increasing bid-ask ratio may indicate growing buying pressure).",
    response_description="Request was successful",
)
async def global_bid_ask_ratio_diff_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: GlobalOrderbookRequest = Depends(get_validator(GlobalOrderbookRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields=["ask", "bid"], resources=resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


global_combined_book_router = APIRouter()


@global_combined_book_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=GlobalCombinedBookResponse,
    summary="Global Combined Book",
    description="Returns a merged order book from all exchanges.",
    response_description="Request was successful",
)
async def global_combined_book_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: GlobalOrderbookRequest = Depends(get_validator(GlobalOrderbookRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields=["ask", "bid"], resources=resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


global_bids_increase_decrease_router = APIRouter()


@global_bids_increase_decrease_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=GlobalBidsIncreaseDecreaseResponse,
    summary="Global Bids Increase Decrease",
    description="Returns the change in total bid volume for each candle compared to its previous candle, based on the selected timeframe. This helps identify whether buying pressure is increasing or decreasing across exchanges and market types.",
    response_description="Request was successful",
)
async def global_bids_increase_decrease_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: GlobalOrderbookRequest = Depends(get_validator(GlobalOrderbookRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields=["ask", "bid"], resources=resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


global_asks_increase_decrease_router = APIRouter()


@global_asks_increase_decrease_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=GlobalAsksIncreaseDecreaseResponse,
    summary="Global Asks Increase Decrease",
    description="Returns the change in total ask volume for each candle compared to its previous candle, based on the selected timeframe. This helps identify whether selling pressure is increasing or decreasing across exchanges and market types.",
    response_description="Request was successful",
)
async def global_asks_increase_decrease_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: GlobalOrderbookRequest = Depends(get_validator(GlobalOrderbookRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields=["ask", "bid"], resources=resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
