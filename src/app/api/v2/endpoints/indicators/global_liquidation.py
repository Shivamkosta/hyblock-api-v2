from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status, Request

from src.app.controllers.global_liquidation import get_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.global_liquidation import GlobalLiquidation, GlobalLiquidationRequest

global_liquidation_router = APIRouter()


@global_liquidation_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[GlobalLiquidation],
    summary="Get Global Liquidation data",
    description="Event where a trader’s leveraged position is forced to close, due to margin not being enough to cover the loss.",
    response_description="Request was successful",
)
async def global_liquidation_handler(request: Request, background_tasks: BackgroundTasks, params: GlobalLiquidationRequest = Depends(get_validator(GlobalLiquidationRequest, is_multi_exchange=True))):
    try:
        params = params or Depends(get_validator(GlobalLiquidationRequest, is_multi_exchange=True))
        return await get_data(request, params, background_tasks, aggregation_fields=["longLiquidation", "shortLiquidation"])
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
