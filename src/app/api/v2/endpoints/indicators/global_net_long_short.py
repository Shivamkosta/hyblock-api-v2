from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorClient

from src.app.controllers.indicators.global_net_long_short import get_data
from src.app.core.database1 import get_db_client
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.global_net_long_short import (
    AnchoredCLSDResponse,
    AnchoredCLSResponse,
    AnchoredGlobalLongShortRequest,
    GlobalNetLongShortDeltaResponse,
    GlobalNetLongShortRequest,
    GlobalNetLongShortResponse,
)

global_net_long_short_router = APIRouter()


@global_net_long_short_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=GlobalNetLongShortResponse,
    summary="Get Global Net Long Short data",
    description="Estimated net longs and net shorts derived from taker orders & open interest.",
    response_description="Request was successful",
)
async def net_long_short_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: GlobalNetLongShortRequest = Depends(get_validator(GlobalNetLongShortRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, db)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


global_net_long_short_delta_router = APIRouter()


@global_net_long_short_delta_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=GlobalNetLongShortDeltaResponse,
    summary="Get Global Net Long Short Delta data",
    description="The difference between Net Longs and Net Shorts.",
    response_description="Request was successful",
)
async def net_long_short_delta_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: GlobalNetLongShortRequest = Depends(get_validator(GlobalNetLongShortRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, db)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


anchored_clsd_router = APIRouter()


@anchored_clsd_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=AnchoredCLSDResponse,
    summary="Get Anchored CLSD data",
    description="Tracks the cumulative sum of net longs and shorts delta (CLSD) with a daily, 4-hourly, or hourly anchor (UTC timezone), allowing clearer insights into net long versus short positioning trends over time.",
    response_description="Request was successful",
)
async def anchored_clsd_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: AnchoredGlobalLongShortRequest = Depends(get_validator(AnchoredGlobalLongShortRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, db)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


anchored_cls_router = APIRouter()


@anchored_cls_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=AnchoredCLSResponse,
    summary="Get Anchored CLS data",
    description="Tracks the cumulative sum of net longs and shorts (CLS) with a daily, 4-hourly, or hourly anchor (UTC timezone), allowing clearer insights into net long versus short positioning trends over time.",
    response_description="Request was successful",
)
async def anchored_cls_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: AnchoredGlobalLongShortRequest = Depends(get_validator(AnchoredGlobalLongShortRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, db)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
