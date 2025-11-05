from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.indicators.global_cvd import get_data
from src.app.core.resource import Resources, get_resources
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.cvd import (
    AnchoredCvdRequest,
    AnchoredCVDResponse,
    BuyVolumeResponse,
    SellVolumeResponse,
    VolumeDeltaRequest,
    VolumeDeltaResponse,
    VolumeRatioRequest,
    VolumeRatioResponse,
    VolumeRequest,
)

buy_volume_router = APIRouter()


@buy_volume_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=BuyVolumeResponse,
    summary="Buy volume",
    description="Aggregates the volume from market buy orders, summing the size of every market order on the buy side to reflect buying pressure.",
    response_description="Request was successful",
)
async def buy_volume_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: VolumeRequest = Depends(get_validator(VolumeRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields=["buyVolume"], resources=resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


sell_volume_router = APIRouter()


@sell_volume_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=SellVolumeResponse,
    summary="Sell volume",
    description="Aggregates the volume from market sell orders, summing the size of every market order on the sell side to reflect sell ing pressure.",
    response_description="Request was successful",
)
async def sell_volume_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: VolumeRequest = Depends(get_validator(VolumeRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields=["sellVolume"], resources=resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


volume_delta_router = APIRouter()


@volume_delta_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=VolumeDeltaResponse,
    summary="Volume delta",
    description="Calculates the difference between buy and sell volume, revealing which side (buy or sell) holds dominance in the market.",
    response_description="Request was successful",
)
async def volume_delta_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: VolumeDeltaRequest = Depends(get_validator(VolumeDeltaRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields=["buyVolume", "sellVolume"], resources=resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


anchored_cvd_router = APIRouter()


@anchored_cvd_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=AnchoredCVDResponse,
    summary="Anchored cvd",
    description="Calculates the Cumulative Volume Delta (CVD), anchored daily, 4-hourly, or hourly (UTC timezone), enabling users to easily track volume shifts relative to previous periods for trend analysis.",
    response_description="Request was successful",
)
async def anchored_cvd_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: AnchoredCvdRequest = Depends(get_validator(AnchoredCvdRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields=["buyVolume", "sellVolume"], resources=resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


volume_ratio_router = APIRouter()


@volume_ratio_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=VolumeRatioResponse,
    summary="Volume ratio",
    description="",
    response_description="Request was successful",
)
async def volume_ratio_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: VolumeRatioRequest = Depends(get_validator(VolumeRatioRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields=["buyVolume", "sellVolume"], resources=resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
