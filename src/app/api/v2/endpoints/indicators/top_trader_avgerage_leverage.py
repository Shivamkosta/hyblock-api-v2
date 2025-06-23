from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorClient

from src.app.controllers.indicators.top_trader_avgerage_leverage import get_data
from src.app.core.database1 import get_db_client
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.top_trader_avgerage_leverage import TopTraderAverageLeverageDeltaResponse, TopTraderAverageLeverageRequest, TopTraderAverageLeverageUsedResponse

average_leverage_used_router = APIRouter()


@average_leverage_used_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=TopTraderAverageLeverageUsedResponse,
    summary="Get Top Trader Average Leverage Used data",
    description="This metric shows the average leverage used in long and short positions by top traders, identified as those within the top percentage holding the largest open position values.",
    response_description="Request was successful",
)
async def average_leverage_used_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: TopTraderAverageLeverageRequest = Depends(get_validator(TopTraderAverageLeverageRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, db)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


average_leverage_delta_router = APIRouter()


@average_leverage_delta_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=TopTraderAverageLeverageDeltaResponse,
    summary="Get Top Trader Average Leverage Delta data",
    description="This metric captures the difference between the average leverage used in long and short positions by top traders, highlighting which side is utilizing more leverage.",
    response_description="Request was successful",
)
async def average_leverage_delta_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: TopTraderAverageLeverageRequest = Depends(get_validator(TopTraderAverageLeverageRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, db)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
