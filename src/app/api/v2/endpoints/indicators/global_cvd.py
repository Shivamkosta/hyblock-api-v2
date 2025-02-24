from typing import List

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.global_cvd import get_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.cvd import (
    AnchoredCvdRequest,
    AnchoredCVDResponse,
    BuyVolumeResponse,
    SellVolumeResponse,
    VolumeDeltaResponse,
    VolumeRequest,
)

buy_volume_router = APIRouter()


@buy_volume_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[BuyVolumeResponse],
    summary="Get Buy volume data",
    description="Aggregates the volume from market buy orders, summing the size of every market order on the buy side to reflect buying pressure.",
    response_description="Request was successful",
)
async def buy_volume_handler(
    request: Request,
    background_tasks: BackgroundTasks,
    params: VolumeRequest = Depends(
        get_validator(VolumeRequest, is_multi_exchange=True)
    ),
):
    try:
        return await get_data(
            request, params, background_tasks, aggregation_fields=["buyVolume"]
        )
    except HTTPException:
        raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )


sell_volume_router = APIRouter()


@sell_volume_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[SellVolumeResponse],
    summary="Get Sell volume data",
    description="Aggregates the volume from market sell orders, summing the size of every market order on the sell side to reflect sell ing pressure.",
    response_description="Request was successful",
)
async def sell_volume_handler(
    request: Request,
    background_tasks: BackgroundTasks,
    params: VolumeRequest = Depends(
        get_validator(VolumeRequest, is_multi_exchange=True)
    ),
):
    try:
        return await get_data(
            request, params, background_tasks, aggregation_fields=["sellVolume"]
        )
    except HTTPException:
        raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )


volume_delta_router = APIRouter()


@volume_delta_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[VolumeDeltaResponse],
    summary="Get volume delta data",
    description="Calculates the difference between buy and sell volume, revealing which side (buy or sell) holds dominance in the market.",
    response_description="Request was successful",
)
async def volume_delta_handler(
    request: Request,
    background_tasks: BackgroundTasks,
    params: VolumeRequest = Depends(
        get_validator(VolumeRequest, is_multi_exchange=True)
    ),
):
    try:
        return await get_data(
            request,
            params,
            background_tasks,
            aggregation_fields=["buyVolume", "sellVolume"],
        )
    except HTTPException:
        raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )


anchored_cvd_router = APIRouter()


@anchored_cvd_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[AnchoredCVDResponse],
    summary="Get anchored cvd data",
    description="Calculates the Cumulative Volume Delta (CVD), anchored daily, 4-hourly, or hourly (UTC timezone), enabling users to easily track volume shifts relative to previous periods for trend analysis.",
    response_description="Request was successful",
)
async def anchored_cvd_handler(
    request: Request,
    background_tasks: BackgroundTasks,
    params: AnchoredCvdRequest = Depends(
        get_validator(AnchoredCvdRequest, is_multi_exchange=True)
    ),
):
    try:
        return await get_data(
            request,
            params,
            background_tasks,
            aggregation_fields=["buyVolume", "sellVolume"],
        )
    except HTTPException:
        raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )
