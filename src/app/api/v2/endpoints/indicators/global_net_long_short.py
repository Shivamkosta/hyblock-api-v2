from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.global_net_long_short import get_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.global_net_long_short import AnchoredCLS, AnchoredCLSD, AnchoredGlobalLongShortRequest, GlobalNetLongShort, GlobalNetLongShortDelta, GlobalNetLongShortRequest

global_net_long_short_router = APIRouter()


@global_net_long_short_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[GlobalNetLongShort],
    summary="Get Global Net Long Short data",
    description="Estimated net longs and net shorts derived from taker orders & open interest.",
    response_description="Request was successful",
)
async def net_long_short_handler(request: Request, background_tasks: BackgroundTasks, params: GlobalNetLongShortRequest = Depends(get_validator(GlobalNetLongShortRequest, is_multi_exchange=True))):
    try:
        params = params or Depends(get_validator(GlobalNetLongShortRequest, is_multi_exchange=True))
        return await get_data(request, params, background_tasks)
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


global_net_long_short_delta_router = APIRouter()


@global_net_long_short_delta_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[GlobalNetLongShortDelta],
    summary="Get Global Net Long Short Delta data",
    description="The difference between Net Longs and Net Shorts.",
    response_description="Request was successful",
)
async def net_long_short_delta_handler(
    request: Request, background_tasks: BackgroundTasks, params: GlobalNetLongShortRequest = Depends(get_validator(GlobalNetLongShortRequest, is_multi_exchange=True))
):
    try:
        params = params or Depends(get_validator(GlobalNetLongShortRequest, is_multi_exchange=True))
        return await get_data(request, params, background_tasks)
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


anchored_clsd_router = APIRouter()


@anchored_clsd_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[AnchoredCLSD],
    summary="Get Anchored CLSD data",
    description="Tracks the cumulative sum of net longs and shorts delta (CLSD) with a daily, 4-hourly, or hourly anchor (UTC timezone), allowing clearer insights into net long versus short positioning trends over time.",
    response_description="Request was successful",
)
async def anchored_clsd_handler(
    request: Request, background_tasks: BackgroundTasks, params: AnchoredGlobalLongShortRequest = Depends(get_validator(AnchoredGlobalLongShortRequest, is_multi_exchange=True))
):
    try:
        params = params or Depends(get_validator(AnchoredGlobalLongShortRequest, is_multi_exchange=True))
        return await get_data(request, params, background_tasks)
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


anchored_cls_router = APIRouter()


@anchored_cls_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[AnchoredCLS],
    summary="Get Anchored CLS data",
    description="Tracks the cumulative sum of net longs and shorts (CLS) with a daily, 4-hourly, or hourly anchor (UTC timezone), allowing clearer insights into net long versus short positioning trends over time.",
    response_description="Request was successful",
)
async def anchored_cls_handler(
    request: Request, background_tasks: BackgroundTasks, params: AnchoredGlobalLongShortRequest = Depends(get_validator(AnchoredGlobalLongShortRequest, is_multi_exchange=True))
):
    try:
        params = params or Depends(get_validator(AnchoredGlobalLongShortRequest, is_multi_exchange=True))
        return await get_data(request, params, background_tasks)
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
