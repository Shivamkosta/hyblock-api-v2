from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorClient

from src.app.controllers.indicators.liquidation_levels import get_data
from src.app.core.database1 import get_db_client
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.liquidation_levels import LiquidationLevelsCountResponse, LiquidationLevelsDeltaCountAndSizeRequest, LiquidationLevelsSizeResponse

anchored_liq_levels_count_delta_router = APIRouter()


@anchored_liq_levels_count_delta_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=LiquidationLevelsCountResponse,
    summary="Get Anchored Cumulative Liquidation Levels Count Delta data",
    description="Anchored Liq Level Count shows the number of buying and selling by dividing the OI Delta from Volume.",
    response_description="Request was successful",
)
async def anchored_liq_levels_count_delta_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: LiquidationLevelsDeltaCountAndSizeRequest = Depends(get_validator(LiquidationLevelsDeltaCountAndSizeRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields=["longLiqLevelCount", "shortLiqLevelCount", "liqLevelCountDelta"], db=db)
    except HTTPException:
        raise raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


anchored_liq_levels_size_delta_router = APIRouter()


@anchored_liq_levels_size_delta_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=LiquidationLevelsSizeResponse,
    summary="Get Anchored Cumulative Liquidation Levels Size Delta data",
    description="Anchored Liq Level Count shows the number of buying and selling by dividing the OI Delta from Volume.",
    response_description="Request was successful",
)
async def anchored_liq_levels_size_delta_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: LiquidationLevelsDeltaCountAndSizeRequest = Depends(get_validator(LiquidationLevelsDeltaCountAndSizeRequest, is_multi_exchange=False)),
):
    try:
        params = params or Depends(get_validator(LiquidationLevelsDeltaCountAndSizeRequest, is_multi_exchange=False))
        return await get_data(request, params, background_tasks, aggregation_fields=["longLiqLevelSize", "shortLiqLevelSize", "liqLevelSizeDelta"], db=db)
    except HTTPException:
        raise raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
