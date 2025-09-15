from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.tools.liq_level_tool.liquidation_level_tool import get_data
from src.app.core.resource import Resources, get_resources
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.tools.liquidation_level_tool import CumulativeLiqLevelRequest, CumulativeLiqLevelResponse, LiquidationLevelRequest, LiquidationLevelResponse

liquidation_levels_router = APIRouter()


@liquidation_levels_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=LiquidationLevelResponse,
    summary="Liquidation Levels",
    description="Liquidation Levels are estimates of potential price levels where liquidation events may occur.",
    response_description="Request was successful",
)
async def liquidation_levels_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: LiquidationLevelRequest = Depends(get_validator(LiquidationLevelRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, resources)
    except HTTPException as e:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message=f"{e}")


cumulative_liq_level_router = APIRouter()


@cumulative_liq_level_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=CumulativeLiqLevelResponse,
    summary="Cumulative Liq Level",
    description="Shows the general statistics of predicted liquidation levels, including the number of open long and short liquidation levels by size and count and the differences between them.",
    response_description="Request was successful",
)
async def cumulative_liq_level_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: CumulativeLiqLevelRequest = Depends(get_validator(CumulativeLiqLevelRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, resources)
    except HTTPException as e:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message=f"{e}")
