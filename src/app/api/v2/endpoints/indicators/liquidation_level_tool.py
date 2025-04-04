from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.liquidation_level_tool import CumulativeLiqLevel, LiquidationLevel, LiquidationLevelRequest
from src.app.tools_controller.liq_level_tool.liquidation_level_tool import get_data

liquidation_levels_router = APIRouter()


@liquidation_levels_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[LiquidationLevel],
    summary="Get Liquidation Levels data",
    description="Liquidation Levels are estimates of potential price levels where liquidation events may occur.",
    response_description="Request was successful",
)
async def liquidation_levels_handler(request: Request, background_tasks: BackgroundTasks, params: LiquidationLevelRequest = Depends(get_validator(LiquidationLevelRequest, is_multi_exchange=False))):
    try:
        params = params or Depends(get_validator(LiquidationLevelRequest, is_multi_exchange=False))
        return await get_data(request, params, background_tasks)
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


cumulative_liq_level_router = APIRouter()


@cumulative_liq_level_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[CumulativeLiqLevel],
    summary="Get Cumulative Liq Level data",
    description="Shows the general statistics of predicted liquidation levels, including the number of open long and short liquidation levels by size and count and the differences between them.",
    response_description="Request was successful",
)
async def cumulative_liq_level_handler(request: Request, background_tasks: BackgroundTasks, params: LiquidationLevelRequest = Depends(get_validator(LiquidationLevelRequest, is_multi_exchange=False))):
    try:
        params = params or Depends(get_validator(LiquidationLevelRequest, is_multi_exchange=False))
        return await get_data(request, params, background_tasks)
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
