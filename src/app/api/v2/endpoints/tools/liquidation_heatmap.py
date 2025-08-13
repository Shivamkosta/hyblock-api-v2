from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.tools.liquidation_heatmap_tool.liquidation_heatmap import get_data
from src.app.core.resource import Resources, get_resources
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.tools.liquidation_heatmap import LiquidationHeatmapRequest, LiquidationHeatmapResponse

liquidation_heatmap_router = APIRouter()


@liquidation_heatmap_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=LiquidationHeatmapResponse,
    summary="Liquidation Heatmap",
    description="The Liquidation Heatmap API endpoint, provided by Hyblock, predicts price buckets where liquidations may occur, enabling traders to visualize and anticipate potential liquidation levels. It delivers data on open predictive liquidations with the most recent timestamp, helping traders identify high-liquidity zones where significant liquidation events are likely.",
    response_description="Request was successful",
)
async def liquidation_heatmap_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: LiquidationHeatmapRequest = Depends(get_validator(LiquidationHeatmapRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
