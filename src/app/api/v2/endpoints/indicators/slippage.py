from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorClient

from src.app.controllers.indicators.slippage import get_data
from src.app.core.database1 import get_db_client
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.slippage import SlippageRequest, SlippageResponse

slippage_router = APIRouter()


@slippage_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=SlippageResponse,
    summary="Get Slippage data",
    description="Slippage is the difference between the expected price of a trade and the actual price at which the trade is executed, which can occur due to delays or insufficient liquidity in the market.",
    response_description="Request was successful",
)
async def slippage_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: SlippageRequest = Depends(get_validator(SlippageRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, db)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
