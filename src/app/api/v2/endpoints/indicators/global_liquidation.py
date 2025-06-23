from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorClient

from src.app.controllers.indicators.global_liquidation import get_data
from src.app.core.database1 import get_db_client
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.global_liquidation import GlobalLiquidationRequest, GlobalLiquidationResponse

global_liquidation_router = APIRouter()


@global_liquidation_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=GlobalLiquidationResponse,
    summary="Get Global Liquidation data",
    description="Event where a trader’s leveraged position is forced to close, due to margin not being enough to cover the loss.",
    response_description="Request was successful",
)
async def global_liquidation_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: GlobalLiquidationRequest = Depends(get_validator(GlobalLiquidationRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields=["longLiquidation", "shortLiquidation"], db=db)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
