from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorClient

from src.app.controllers.tools.oi_profile_tool.volume_oi_profile import get_data
from src.app.core.database1 import get_db_client
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.tools.volume_oi_profile import OIProfileRequest, VolumeOIProfileResponse, VolumeProfileRequest

open_interest_profile_router = APIRouter()


@open_interest_profile_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=VolumeOIProfileResponse,
    summary="Get Open Interest Profile data",
    description="Open Interest Profile identifies where positions have opened or closed historically rather than showing where market buying and market selling.",
    response_description="Request was successful",
)
async def oi_profile_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: OIProfileRequest = Depends(get_validator(OIProfileRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, db)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


volume_profile_router = APIRouter()


@volume_profile_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=VolumeOIProfileResponse,
    summary="Get Volume Profile data",
    description="Volume Profile shows the amount of buying and selling at each price level.",
    response_description="Request was successful",
)
async def volume_profile_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: VolumeProfileRequest = Depends(get_validator(VolumeProfileRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, db)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
