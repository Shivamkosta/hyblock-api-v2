from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorClient

from src.app.controllers.indicators.whale_retail import get_data
from src.app.core.database1 import get_db_client
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.whale_retail import AnchoredWhaleRetailDeltaResponse, AnchoredWhaleRetailRequest, WhaleRetailDeltaResponse, WhaleRetailRequest

whale_retail_router = APIRouter()


@whale_retail_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=WhaleRetailDeltaResponse,
    summary="Get Whale Retail Delta data",
    description="This is the difference between top trader positions long% ('whales') and global accounts long% ('retail').",
    response_description="Request was successful",
)
async def whale_retail_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: WhaleRetailRequest = Depends(get_validator(WhaleRetailRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, db)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


anchored_whale_retail_router = APIRouter()


@anchored_whale_retail_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=AnchoredWhaleRetailDeltaResponse,
    summary="Get Anchored Whale Retail Delta data",
    description="Measures whale vs retail delta anchored daily, 4-hourly, or hourly (UTC timezone), calculating the difference between the long percentage of top trader positions ('whales') and the long percentage of global accounts ('retail') on Binance. Top trader positions are those within the top 20% in terms of margin or balance, as classified by Binance. For example, if top trader positions have a long percentage of 65% and global accounts have a long percentage of 55%, the whale-retail delta is +10. This endpoint provides insights into the divergence in market sentiment between Binance's top traders positions and the broader retail account base.",
    response_description="Request was successful",
)
async def anchored_whale_retail_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: AnchoredWhaleRetailRequest = Depends(get_validator(AnchoredWhaleRetailRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, db)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Internal Server Error")
