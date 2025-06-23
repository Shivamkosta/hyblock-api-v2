from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorClient

from src.app.controllers.indicators.bvol_dvol import get_data
from src.app.core.database1 import get_db_client
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.bvol_dvol import BvolDvolRequest, BvolDvolResponse

bvol_router = APIRouter()


@bvol_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=BvolDvolResponse,
    summary="Get Bvol data",
    description="Users can use Binance Volatility Inex to gauge market sentiments, improve risk management, and make more informed trading decisions on Binance Options. A high BVOL indicates that significant price changes are anticipated, while a low BVOL suggests minor price fluctuations are expected.",
    response_description="Request was successful",
)
async def bvol_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: BvolDvolRequest = Depends(get_validator(BvolDvolRequest, is_multi_exchange=False)),
):
    try:
        params = params or Depends(get_validator(BvolDvolRequest, is_multi_exchange=False))
        return await get_data(request, params, background_tasks, db)
    except HTTPException:
        raise raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


dvol_router = APIRouter()


@dvol_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=BvolDvolResponse,
    summary="Get Dvol data",
    description="This deribit implied volatility index uses the implied volatility smile of the relevant expiries to output one number that gives a gauge of the 30 day annualised implied volatility. The DVOL is forward-looking volatility. What does the calculated value mean? It gives the 30 day (forward-looking) annualised expectation of volatilit.",
    response_description="Request was successful",
)
async def dvol_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: BvolDvolRequest = Depends(get_validator(BvolDvolRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, db)
    except HTTPException:
        raise raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
