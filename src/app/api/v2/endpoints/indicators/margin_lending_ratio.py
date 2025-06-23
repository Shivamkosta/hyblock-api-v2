from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorClient

from src.app.controllers.indicators.margin_lending_ratio import get_data
from src.app.core.database1 import get_db_client
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.margin_lending_ratio import MarginLendingRatioRequest, MarginLendingRatioResponse

margin_lending_ratio_router = APIRouter()


@margin_lending_ratio_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=MarginLendingRatioResponse,
    summary="Get Margin Lending Ratio data",
    description="This indicator shows the ratio of cumulative data value between BTC/USDT leverage quote currency (USDT) and underlying asset (BTC) over a given period of time.",
    response_description="Request was successful",
)
async def margin_lending_ratio_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: MarginLendingRatioRequest = Depends(get_validator(MarginLendingRatioRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, db)
    except HTTPException:
        raise raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
