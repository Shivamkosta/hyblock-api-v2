from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
import traceback
from typing import List
from src.app.controllers.global_cvd import get_data
from src.app.core.logger import log_error
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.cvd import VolumeRequest, BuyVolumeResponse, SellVolumeResponse

buy_volume_router = APIRouter()
@buy_volume_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[BuyVolumeResponse],
    summary="Get Buy volume data",
    description="Aggregates the volume from market buy orders, summing the size of every market order on the buy side to reflect buying pressure.",
    response_description="Request was successful"
)
async def handler(background_tasks: BackgroundTasks, params: VolumeRequest = Depends(get_validator(VolumeRequest, is_multi_exchange=True))):
    try:
       return await get_data(params, background_tasks, aggregation_fields = ['buyVolume'])
    except HTTPException as e:
        log_error(f"Unexpected error: {e}\n{traceback.format_exc()}")


sell_volume_router = APIRouter()
@sell_volume_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[SellVolumeResponse],
    summary="Get Sell volume data",
    description="Aggregates the volume from market sell orders, summing the size of every market order on the sell side to reflect sell ing pressure.",
    response_description="Request was successful"
)
async def handler(background_tasks: BackgroundTasks, params: VolumeRequest = Depends(get_validator(VolumeRequest, is_multi_exchange=True))):
    try:
       return await get_data(params, background_tasks, aggregation_fields = ['sellVolume'])
    except HTTPException as e:
        log_error(f"Unexpected error: {e}\n{traceback.format_exc()}")