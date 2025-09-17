from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.indicators.toptrader import get_data
from src.app.core.resource import Resources, get_resources
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.toptrader import (
    AnchoredTopTraderAccountsResponse,
    AnchoredTopTraderPositionsResponse,
    AnchoredTopTraderRequest,
    TopTraderAccountsResponse,
    TopTraderPositionsResponse,
    TTRequest,
)

top_trader_acc_router = APIRouter()


@top_trader_acc_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=TopTraderAccountsResponse,
    summary="Top Trader Accounts",
    description="This measures the total number of top trader accounts that are long (or short). Note, top traders do not necessarily mean the best traders or those with the highest profits, but rather classifies top traders as accounts with the top20% in margin. This indicator is similar to Global Long Accounts with the only difference being that it focuses on the top 20% accounts.",
    response_description="Request was successful",
)
async def top_trader_acc_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: TTRequest = Depends(
        get_validator(
            TTRequest,
            is_multi_exchange=False,
        )
    ),
):
    try:
        return await get_data(request, params, background_tasks, resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


top_trader_pos_router = APIRouter()


@top_trader_pos_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=TopTraderPositionsResponse,
    summary="Top Trader Positions",
    description="This measures the total number of top trader positions that are long (or short). The key difference here is that instead of looking at accounts, it instead looks at positions.",
    response_description="Request was successful",
)
async def top_trader_pos_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: TTRequest = Depends(
        get_validator(
            TTRequest,
            is_multi_exchange=False,
        )
    ),
):
    try:
        return await get_data(request, params, background_tasks, resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


anchored_top_trader_acc_router = APIRouter()


@anchored_top_trader_acc_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=AnchoredTopTraderAccountsResponse,
    summary="Anchored Top Trader Accounts",
    description="Measures top trader accounts, anchored daily, 4-hourly, or hourly (UTC timezone), capturing the total number of top trader accounts on Binance holding long or short positions. Top trader accounts are defined as those within the top 20% in terms of margin or balance, as classified by Binance, and do not necessarily represent the best traders or those with the highest profits. Each top trader account is counted as a single 'vote' to determine the percentage of accounts that are net long or net short. For example, if there are 100,000 top trader accounts and 60,000 are net long, the top trader accounts long percentage is 60%, and the short percentage is 40%. This endpoint provides insights into the market sentiment and directional bias among Binance's top trader accounts.",
    response_description="Request was successful",
)
async def anchored_top_trader_acc_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: AnchoredTopTraderRequest = Depends(
        get_validator(
            AnchoredTopTraderRequest,
            is_multi_exchange=False,
        )
    ),
):
    try:
        return await get_data(request, params, background_tasks, resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


anchored_top_trader_pos_router = APIRouter()


@anchored_top_trader_pos_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=AnchoredTopTraderPositionsResponse,
    summary="Anchored Top Trader Positions",
    description="Measures top trader positions, anchored daily, 4-hourly, or hourly (UTC timezone), capturing the total number of top trader positions on Binance that are long or short. Top trader positions are defined as those within the top 20% in terms of margin or balance, as classified by Binance. Unlike account-based metrics, this endpoint focuses on individual positions (size). For example, if top trader positions hold $100,000 positions and $60,000 are long, the top trader positions long percentage is 60%, and the short percentage is 40%. This endpoint provides insights into the market sentiment and directional bias reflected in the positions of Binance's top traders.",
    response_description="Request was successful",
)
async def anchored_top_trader_pos_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: AnchoredTopTraderRequest = Depends(
        get_validator(
            AnchoredTopTraderRequest,
            is_multi_exchange=False,
        )
    ),
):
    try:
        return await get_data(request, params, background_tasks, resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
