from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorClient

from src.app.controllers.indicators.p2p_premium import get_data
from src.app.core.database1 import get_db_client
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.p2p_premium import PremiumP2PRequest, PremiumP2PResponse

premium_p2p_router = APIRouter()


@premium_p2p_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=PremiumP2PResponse,
    summary="Get Premium P2P data",
    description="The relative ratio of USDT and USDC relative to the 1:1 USD peg, otherwise known as 'premium', on the Okx peer-to-peer market.",
    response_description="Request was successful",
)
async def fear_and_greed_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: PremiumP2PRequest = Depends(get_validator(PremiumP2PRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, db)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
