from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel

from src.app.controllers.tools.position_heatmap.position_heatmap import get_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.tools.position_heatmap import PositionHeatmapToolRequest, PositionHeatmapToolResponse

position_heatmap_router = APIRouter()


# Generic handler factory
def create_position_heatmap_handler(router: APIRouter, request_model: type(BaseModel), summary: str, description: str):
    @router.get(
        "",
        status_code=status.HTTP_200_OK,
        response_model=PositionHeatmapToolResponse,
        summary=summary,
        description=description,
        response_description="Request was successful",
    )
    async def position_heatmap_handler(
        request: Request,
        params: request_model = Depends(get_validator(request_model, is_multi_exchange=False)),
    ):
        try:
            return await get_data(request, params)
        except HTTPException:
            return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Internal Server Error")


create_position_heatmap_handler(
    router=position_heatmap_router,
    request_model=PositionHeatmapToolRequest,
    summary="Get Positions Heatmap Data",
    description="This provides the latest data snapshot with dynamic min/max color scaling. It helps reduce visual noise and emphasizes key value ranges, making it easier to identify significant data points at a glance. Ideal for dashboards and visualizations that require focused insights from the most recent data.",
)
