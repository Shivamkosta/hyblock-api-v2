from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.liquidation_heatmap import LiquidationHeatmap, LiquidationHeatmapRequest
from src.app.tools_controller.liquidation_heatmap_tool.liquidation_heatmap import get_data

liquidation_heatmap_router = APIRouter()


@liquidation_heatmap_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[LiquidationHeatmap],
    summary="Get Liquidation Heatmap data",
    description="The Liquidation Heatmap calculates the liquidation levels based on market data and different leverage amounts. The calculated levels are then added to a price bucket on the chart.",
    response_description="Request was successful",
)
async def liquidation_heatmap_handler(
    request: Request, background_tasks: BackgroundTasks, params: LiquidationHeatmapRequest = Depends(get_validator(LiquidationHeatmapRequest, is_multi_exchange=True))
):
    try:
        params = params or Depends(get_validator(LiquidationHeatmapRequest, is_multi_exchange=True))
        return await get_data(request, params, background_tasks)
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
