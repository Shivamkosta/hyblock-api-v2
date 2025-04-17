from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.liquidation_levels import get_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.liquidation_levels import AnchoredLiquidationLevelsCount, AnchoredLiquidationLevelsSize, LiquidationLevelsDeltaCountAndSizeRequest, LiquidationLevelsRequest

anchored_liq_levels_count_router = APIRouter()


@anchored_liq_levels_count_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[AnchoredLiquidationLevelsCount],
    summary="Get Anchored Liquidation Levels Count data",
    description="Measures liquidation level count, anchored daily, 4-hourly, or hourly (UTC timezone), providing the count of predicted liquidation levels for open long liquidation levels and short liquidation levels. The endpoint outputs the number of long liquidation levels, short liquidation levels, and the delta between them. This endpoint helps users understand the imbalance between the number of open long and short liquidations levels.",
    response_description="Request was successful",
)
async def anchored_liq_levels_count_handler(
    request: Request, background_tasks: BackgroundTasks, params: LiquidationLevelsRequest = Depends(get_validator(LiquidationLevelsRequest, is_multi_exchange=False))
):
    try:
        params = params or Depends(get_validator(LiquidationLevelsRequest, is_multi_exchange=False))
        return await get_data(request, params, background_tasks, aggregation_fields=["totalCount"])
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


anchored_liq_levels_size_router = APIRouter()


@anchored_liq_levels_size_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[AnchoredLiquidationLevelsSize],
    summary="Get Anchored Liquidation Levels Size data",
    description=" Measures liquidation level size, anchored daily, 4-hourly, or hourly (UTC timezone), providing the count of predicted liquidation size for open long liquidation levels and short liquidation levels. The endpoint total size of long liquidation levels, short liquidation levels, and the delta between them. This endpoint helps users understand the imbalance between the size of open long and short liquidations levels.",
    response_description="Request was successful",
)
async def anchored_liq_levels_size_handler(
    request: Request, background_tasks: BackgroundTasks, params: LiquidationLevelsRequest = Depends(get_validator(LiquidationLevelsRequest, is_multi_exchange=False))
):
    try:
        params = params or Depends(get_validator(LiquidationLevelsRequest, is_multi_exchange=False))
        return await get_data(request, params, background_tasks, aggregation_fields=["totalSize"])
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


anchored_liq_levels_count_delta_router = APIRouter()


@anchored_liq_levels_count_delta_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[AnchoredLiquidationLevelsCount],
    summary="Get Anchored Cumulative Liquidation Levels Count Delta data",
    description="Anchored Liq Level Count shows the number of buying and selling by dividing the OI Delta from Volume.",
    response_description="Request was successful",
)
async def anchored_liq_levels_count_delta_handler(
    request: Request, background_tasks: BackgroundTasks, params: LiquidationLevelsDeltaCountAndSizeRequest = Depends(get_validator(LiquidationLevelsDeltaCountAndSizeRequest, is_multi_exchange=False))
):
    try:
        params = params or Depends(get_validator(LiquidationLevelsDeltaCountAndSizeRequest, is_multi_exchange=False))
        return await get_data(request, params, background_tasks, aggregation_fields=["totalCount", "totalSize"])
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


anchored_liq_levels_size_delta_router = APIRouter()


@anchored_liq_levels_size_delta_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[AnchoredLiquidationLevelsSize],
    summary="Get Anchored Cumulative Liquidation Levels Size Delta data",
    description="Anchored Liq Level Count shows the number of buying and selling by dividing the OI Delta from Volume.",
    response_description="Request was successful",
)
async def anchored_liq_levels_size_delta_handler(
    request: Request, background_tasks: BackgroundTasks, params: LiquidationLevelsDeltaCountAndSizeRequest = Depends(get_validator(LiquidationLevelsDeltaCountAndSizeRequest, is_multi_exchange=False))
):
    try:
        params = params or Depends(get_validator(LiquidationLevelsDeltaCountAndSizeRequest, is_multi_exchange=False))
        return await get_data(request, params, background_tasks, aggregation_fields=["totalSize"])
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
