from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.volume_oi_profile import OIProfileRequest, VolumeOIProfile, VolumeProfileRequest
from src.app.tools_controller.oi_profile_tool.volume_oi_profile import get_data

open_interest_profile_router = APIRouter()


@open_interest_profile_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[VolumeOIProfile],
    summary="Get Open Interest Profile data",
    description="Open Interest Profile identifies where positions have opened or closed historically rather than showing where market buying and market selling.",
    response_description="Request was successful",
)
async def oi_profile_handler(request: Request, background_tasks: BackgroundTasks, params: OIProfileRequest = Depends(get_validator(OIProfileRequest, is_multi_exchange=False))):
    try:
        params = params or Depends(get_validator(OIProfileRequest, is_multi_exchange=False))
        return await get_data(request, params, background_tasks)
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


volume_profile_router = APIRouter()


@volume_profile_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[VolumeOIProfile],
    summary="Get Volume Profile data",
    description="Volume Profile shows the amount of buying and selling at each price level.",
    response_description="Request was successful",
)
async def volume_profile_handler(request: Request, background_tasks: BackgroundTasks, params: VolumeProfileRequest = Depends(get_validator(VolumeProfileRequest, is_multi_exchange=False))):
    try:
        params = params or Depends(get_validator(VolumeProfileRequest, is_multi_exchange=False))
        return await get_data(request, params, background_tasks)
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
