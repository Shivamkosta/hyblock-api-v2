from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.indicators.liquidation_levels import get_data
from src.app.core.resource import Resources, get_resources
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.liquidation_levels import LiqLevelsCountResponse, LiqLevelsSizeResponse, LiquidationLevelsCountAndSizeRequest

liq_levels_count_router = APIRouter()


@liq_levels_count_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=LiqLevelsCountResponse,
    summary="Liquidation Levels Count",
    description="Tracks the number of predicted liquidation levels in two modes:<br>"
    "<ul>"
    "<li><b>Anchored:</b> Aggregated at fixed time intervals "
    "(daily, 4-hourly, or hourly, UTC).</li>"
    "<li><b>Non-Anchored:</b> Based on the most recent snapshot "
    "without anchoring.</li>"
    "</ul><br>"
    "For each mode, it reports:<br>"
    "<ul> "
    "<li><b>Total counts</b> of long and short liquidation levels</li>"
    "<li><b>Delta:</b> Difference between long and short counts</li>"
    "</ul>"
    "This indicator helps pinpoint areas of liquidation pressure and reveals whether positioning skews toward longs or shorts. Users can choose between anchored or non-anchored views to fit their analysis. ",
    response_description="Request was successful",
)
async def liq_levels_count_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: LiquidationLevelsCountAndSizeRequest = Depends(get_validator(LiquidationLevelsCountAndSizeRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields=["longLiqLevelCount", "shortLiqLevelCount", "liqLevelCountDelta"], resources=resources)
    except HTTPException:
        raise raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


liq_levels_size_router = APIRouter()


@liq_levels_size_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=LiqLevelsSizeResponse,
    summary="Liquidation Levels Size",
    description="<b>Measures the relative strength</b> of predicted liquidation levels to compare zones of potential liquidation pressure. Available in two modes:<br>"
    "<ul>"
    "<li><b>Anchored:</b> Aggregated at fixed intervals (daily, 4-hourly, or hourly, UTC).</li>"
    "<li><b>Non-Anchored:</b> Based on the latest snapshot.</li>"
    "</ul><br>"
    "For each mode, it highlights:<br>"
    "<ul> "
    "<li><b>Relative long vs. short strength</b></li>"
    "<li><b>Delta:</b> Imbalance between long and short liquidation levels</li>"
    "</ul>"
    "This helps spot where liquidation clusters may be more influential and whether positioning skews to one side.",
    response_description="Request was successful",
)
async def liq_levels_size_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: LiquidationLevelsCountAndSizeRequest = Depends(get_validator(LiquidationLevelsCountAndSizeRequest, is_multi_exchange=False)),
):
    try:
        params = params or Depends(get_validator(LiquidationLevelsCountAndSizeRequest, is_multi_exchange=False))
        return await get_data(request, params, background_tasks, aggregation_fields=["longLiqLevelSize", "shortLiqLevelSize", "liqLevelSizeDelta"], resources=resources)
    except HTTPException:
        raise raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
