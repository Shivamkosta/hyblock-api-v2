from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.indicators.liquidation_levels import get_data
from src.app.core.resource import Resources, get_resources
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.liquidation_levels import LiquidationLevelsCountResponse, LiquidationLevelsDeltaCountAndSizeRequest, LiquidationLevelsSizeResponse

anchored_liq_levels_count_delta_router = APIRouter()


@anchored_liq_levels_count_delta_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=LiquidationLevelsCountResponse,
    summary="Anchored Liquidation Levels Count",
    description="Measures the number of predicted liquidation levels, anchored daily, 4-hourly, or hourly (UTC timezone). It captures the total count of long and short liquidation levels at each anchor point, along with the delta (difference between long and short counts). This provides insights into where liquidation pressure is concentrated and whether it skews toward longs or shorts.",
    response_description="Request was successful",
)
async def anchored_liq_levels_count_delta_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: LiquidationLevelsDeltaCountAndSizeRequest = Depends(get_validator(LiquidationLevelsDeltaCountAndSizeRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields=["longLiqLevelCount", "shortLiqLevelCount", "liqLevelCountDelta"], resources=resources)
    except HTTPException:
        raise raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


anchored_liq_levels_size_delta_router = APIRouter()


@anchored_liq_levels_size_delta_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=LiquidationLevelsSizeResponse,
    summary="Anchored Liquidation Levels Size",
    description="Measures the aggregated size of predicted liquidation levels, anchored daily, 4-hourly, or hourly (UTC timezone). It calculates the total notional size of long and short liquidation levels at each anchor point, along with the delta (difference between long and short sizes). This highlights not only the magnitude of potential liquidation events but also the directional imbalance between long and short positioning.",
    response_description="Request was successful",
)
async def anchored_liq_levels_size_delta_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: LiquidationLevelsDeltaCountAndSizeRequest = Depends(get_validator(LiquidationLevelsDeltaCountAndSizeRequest, is_multi_exchange=False)),
):
    try:
        params = params or Depends(get_validator(LiquidationLevelsDeltaCountAndSizeRequest, is_multi_exchange=False))
        return await get_data(request, params, background_tasks, aggregation_fields=["longLiqLevelSize", "shortLiqLevelSize", "liqLevelSizeDelta"], resources=resources)
    except HTTPException:
        raise raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
