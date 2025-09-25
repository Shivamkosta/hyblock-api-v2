from typing import TypeVar

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from pydantic import BaseModel

from src.app.controllers.tools.position_heatmap.position_heatmap import get_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.tools.position_heatmap import PositionHeatmapToolRequest, PositionHeatmapToolResponse

T = TypeVar("T", bound=BaseModel)

position_heatmap_router = APIRouter()


# Generic handler factory
def create_position_heatmap_handler(router: APIRouter, request_model: type[T], summary: str, description: str):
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
        background_tasks: BackgroundTasks,
        params: T = Depends(get_validator(request_model, is_multi_exchange=False)),
    ):
        try:
            return await get_data(request, background_tasks, params)
        except HTTPException as e:
            raise raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message=f"{e}")


create_position_heatmap_handler(
    router=position_heatmap_router,
    request_model=PositionHeatmapToolRequest,
    summary="Positions Heatmap Data",
    description="The Positions Heatmap API endpoint tracks open interest, net longs, net shorts, and net long-short delta across price buckets, visualizing where traders are opening or closing positions. It provides insights into market sentiment, support/resistance zones, and potential trapped traders, with data reflecting the most recent timestamp only for up-to-date market positioning.",
)
