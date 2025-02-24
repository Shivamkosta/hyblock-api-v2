from typing import List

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

bid_ask_ob_router = APIRouter()


@bid_ask_ob_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[OBBidAskResponse],
    summary="Get Bid Ask data",
    description="A bid (or limit buy) is a “passive” buyer who advertises the price and size they would like to buy at. An asks (or limit sell) is a “passive” seller who advertises the price and size they would like to sell at.",
    response_description="Request was successful",
)
async def bid_ask_handler(
    request: Request,
    background_tasks: BackgroundTasks,
    params: OBRequest = Depends(get_validator(OBRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(
            request, params, background_tasks, aggregation_fields=["bid", "ask"]
        )
    except HTTPException:
        raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )


bid_ask_ratio_ob_router = APIRouter()


@bid_ask_ratio_ob_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[OBBidAskRatioResponse],
    summary="Get Bid Ask Ratio data",
    description="Bid Ask Ratio is an oscillator that ranges from -1 to 1. The mathematical formula is (Bids - Asks) / (Bids + Asks).",
    response_description="Request was successful",
)
async def bid_ask_ratio_handler(
    request: Request,
    background_tasks: BackgroundTasks,
    params: OBRequest = Depends(get_validator(OBRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(
            request, params, background_tasks, aggregation_fields=["bid", "ask"]
        )
    except HTTPException:
        raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )


bid_ask_delta_ob_router = APIRouter()


@bid_ask_delta_ob_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[OBBidAskDeltaResponse],
    summary="Get Bid Ask Delta data",
    description="Evaluate the immediate disparity between buy and sell orders.",
    response_description="Request was successful",
)
async def bid_ask_delta_handler(
    request: Request,
    background_tasks: BackgroundTasks,
    params: OBRequest = Depends(get_validator(OBRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(
            request, params, background_tasks, aggregation_fields=["bid", "ask"]
        )
    except HTTPException:
        raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )


bid_ask_ratio_diff_ob_router = APIRouter()


@bid_ask_ratio_diff_ob_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[OBBidAskRatioDiffResponse],
    summary="Get Bid Ask Ratio Diff data",
    description="Change in orderbook bid ask ratio over a specified period of time",
    response_description="Request was successful",
)
async def bid_ask_ratio_diff_handler(
    request: Request,
    background_tasks: BackgroundTasks,
    params: OBRequest = Depends(get_validator(OBRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(
            request, params, background_tasks, aggregation_fields=["bid", "ask"]
        )
    except HTTPException:
        raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )


combined_book_ob_router = APIRouter()


@combined_book_ob_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[OBCombinedBookResponse],
    summary="Get Combined Book data",
    description="A consolidated perspective of the market's orderbook dynamics.",
    response_description="Request was successful",
)
async def combined_book_handler(
    request: Request,
    background_tasks: BackgroundTasks,
    params: OBRequest = Depends(get_validator(OBRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(
            request, params, background_tasks, aggregation_fields=["bid", "ask"]
        )
    except HTTPException:
        raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )


asks_increase_decrease_ob_router = APIRouter()


@asks_increase_decrease_ob_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[OBAsksIncreaseDecreaseResponse],
    summary="Get Asks Increase Decrease data",
    description="Change in orderbook Asks over a specific time period. The mathematical formula is Current Ask - Previous Ask",
    response_description="Request was successful",
)
async def asks_increase_decrease_handler(
    request: Request,
    background_tasks: BackgroundTasks,
    params: OBRequest = Depends(get_validator(OBRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(
            request, params, background_tasks, aggregation_fields=["ask", "bid"]
        )
    except HTTPException:
        raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )


bids_increase_decrease_ob_router = APIRouter()


@bids_increase_decrease_ob_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[OBBidsIncreaseDecreaseResponse],
    summary="Get Bids Increase Decrease data",
    description="Change in orderbook Bids over a specific time period. The mathematical formula is Current Bid - Previous Bid",
    response_description="Request was successful",
)
async def bids_increase_decrease_handler(
    request: Request,
    background_tasks: BackgroundTasks,
    params: OBRequest = Depends(get_validator(OBRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(
            request, params, background_tasks, aggregation_fields=["ask", "bid"]
        )
    except HTTPException:
        raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )


bid_ask_spread_ob_router = APIRouter()


@bid_ask_spread_ob_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[OBBidAskSpreadResponse],
    summary="Get Bid Ask Spread data",
    description="Anchored Liq Level Count shows the number of buying and selling by dividing the OI Delta from Volume.",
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
            message="Interval Server Error",
        )
