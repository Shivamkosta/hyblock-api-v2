from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.indicators.global_liquidation import get_data
from src.app.core.resource import Resources, get_resources
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.global_liquidation import LiquidationRequest, LiquidationResponse

global_liquidation_router = APIRouter()


@global_liquidation_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=LiquidationResponse,
    summary="Liquidation",
    description="Event where a trader’s leveraged position is forced to close, due to margin not being enough to cover the loss.",
    response_description="Request was successful",
)
async def global_liquidation_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: LiquidationRequest = Depends(get_validator(LiquidationRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields=["longLiquidation", "shortLiquidation"], resources=resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
