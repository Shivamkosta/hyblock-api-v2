from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status, Request
import traceback
from typing import List
from src.app.controllers.orderbook import get_data
from src.app.core.logger import log_error
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.orderbook import OBRequest, OBBidAskResponse, OBBidAskRatioResponse, OBBidAskDeltaResponse, OBBidAskRatioDiffResponse, OBCombinedBookResponse

bid_ask_ob_router = APIRouter()
@bid_ask_ob_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[OBBidAskResponse],
    summary="Get Bid Ask data",
    description="A bid (or limit buy) is a “passive” buyer who advertises the price and size they would like to buy at. An asks (or limit sell) is a “passive” seller who advertises the price and size they would like to sell at.",
    response_description="Request was successful"
)
async def handler(request: Request, background_tasks: BackgroundTasks, params: OBRequest = Depends(get_validator(OBRequest, is_multi_exchange=True))):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields = ['bid', 'ask'])
    except HTTPException as e:
        log_error(f"Unexpected error: {e}\n{traceback.format_exc()}")

bid_ask_ratio_ob_router = APIRouter()
@bid_ask_ratio_ob_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[OBBidAskRatioResponse],
    summary="Get Bid Ask Ratio data",
    description="Bid Ask Ratio is an oscillator that ranges from -1 to 1. The mathematical formula is (Bids - Asks) / (Bids + Asks).",
    response_description="Request was successful"
)
async def handler(request: Request, background_tasks: BackgroundTasks, params: OBRequest = Depends(get_validator(OBRequest, is_multi_exchange=True))):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields = ['bid', 'ask'])
    except HTTPException as e:
        log_error(f"Unexpected error: {e}\n{traceback.format_exc()}")

bid_ask_delta_ob_router = APIRouter()
@bid_ask_delta_ob_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[OBBidAskDeltaResponse],
    summary="Get Bid Ask Delta data",
    description="Evaluate the immediate disparity between buy and sell orders.",
    response_description="Request was successful"
)
async def handler(request: Request, background_tasks: BackgroundTasks, params: OBRequest = Depends(get_validator(OBRequest, is_multi_exchange=True))):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields = ['bid', 'ask'])
    except HTTPException as e:
        log_error(f"Unexpected error: {e}\n{traceback.format_exc()}")

bid_ask_ratio_diff_ob_router = APIRouter()
@bid_ask_ratio_diff_ob_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[OBBidAskRatioDiffResponse],
    summary="Get Bid Ask Ratio Diff data",
    description="Change in orderbook bid ask ratio over a specified period of time",
    response_description="Request was successful"
)
async def handler(request: Request, background_tasks: BackgroundTasks, params: OBRequest = Depends(get_validator(OBRequest, is_multi_exchange=True))):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields = ['bid', 'ask'])
    except HTTPException as e:
        log_error(f"Unexpected error: {e}\n{traceback.format_exc()}")

combined_book_ob_router = APIRouter()
@combined_book_ob_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[OBCombinedBookResponse],
    summary="Get Combined Book data",
    description="A consolidated perspective of the market's orderbook dynamics.",
    response_description="Request was successful"
)
async def handler(request: Request, background_tasks: BackgroundTasks, params: OBRequest = Depends(get_validator(OBRequest, is_multi_exchange=True))):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields = ['bid', 'ask'])
    except HTTPException as e:
        log_error(f"Unexpected error: {e}\n{traceback.format_exc()}")

