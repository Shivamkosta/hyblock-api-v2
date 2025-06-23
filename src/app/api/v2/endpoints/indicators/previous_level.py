from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorClient

from src.app.controllers.indicators.previous_level import get_data
from src.app.core.database1 import get_db_client
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.previous_level import PreviousDayLevelResponse, PreviousLevelRequest, PreviousWeekMonthLevelResponse

previous_day_level_router = APIRouter()


@previous_day_level_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=PreviousDayLevelResponse,
    summary="Get Previous Day Level data",
    description="Tracks key technical levels from the previous day (UTC). These key levels are previous day high, previous day low, previous day open, and previous day equilibrium (which is the average of high and low).",
    response_description="Request was successful",
)
async def previous_day_level_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: PreviousLevelRequest = Depends(get_validator(PreviousLevelRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields=["pdOpen", "pdHigh", "pdLow", "pdEq"], db=db)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


previous_month_level_router = APIRouter()


@previous_month_level_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=PreviousWeekMonthLevelResponse,
    summary="Get Previous Month Level data",
    description="Tracks key technical levels from the previous month (UTC). These key levels are previous month high, previous month low, previous month open, and previous month equilibrium (which is the average of high and low).",
    response_description="Request was successful",
)
async def previous_month_level_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: PreviousLevelRequest = Depends(get_validator(PreviousLevelRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields=["pdOpen", "pdHigh", "pdLow", "pdEq"], db=db)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


previous_week_level_router = APIRouter()


@previous_week_level_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=PreviousWeekMonthLevelResponse,
    summary="Get Previous Week Level data",
    description="Tracks key technical levels from the previous week (UTC). These key levels are previous week high, previous week low, previous week open, and previous week equilibrium (which is the average of high and low).",
    response_description="Request was successful",
)
async def previous_week_level_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: PreviousLevelRequest = Depends(get_validator(PreviousLevelRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields=["pdOpen", "pdHigh", "pdLow", "pdEq"], db=db)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
