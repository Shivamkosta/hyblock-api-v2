from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorClient

from src.app.controllers.indicators.liquidation_levels_trading_view import get_data
from src.app.core.database1 import get_db_client
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.liquidation_levels_trading_view import LiquidationLevelsTVRequest, LiquidationLevelsTVResponse

liquidation_levels_tv = APIRouter()


@liquidation_levels_tv.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=LiquidationLevelsTVResponse,
    summary="Get Liquidation Levels Trading View data",
    description="This endpoint provides access to open liquidation levels for specified coins and exchanges on TradingView charts, retrieving detailed information based on filters like leverage, position, tier, open duration, and open interest delta to volume ratio (oidv).",
    response_description="Request was successful",
)
async def liquidation_levels_tv_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: LiquidationLevelsTVRequest = Depends(get_validator(LiquidationLevelsTVRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, db)
    except HTTPException:
        raise raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
