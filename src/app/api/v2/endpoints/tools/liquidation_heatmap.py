from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorClient

from src.app.controllers.tools.liquidation_heatmap_tool.liquidation_heatmap import get_data
from src.app.core.database1 import get_db_client
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.tools.liquidation_heatmap import LiquidationHeatmapRequest, LiquidationHeatmapResponse

liquidation_heatmap_router = APIRouter()


@liquidation_heatmap_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=LiquidationHeatmapResponse,
    summary="Get Liquidation Heatmap data",
    description="The Liquidation Heatmap calculates the liquidation levels based on market data and different leverage amounts. The calculated levels are then added to a price bucket on the chart.",
    response_description="Request was successful",
)
async def liquidation_heatmap_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: LiquidationHeatmapRequest = Depends(get_validator(LiquidationHeatmapRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, db)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
