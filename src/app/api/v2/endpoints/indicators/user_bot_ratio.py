from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorClient

from src.app.controllers.indicators.user_bot_ratio import get_data
from src.app.core.database1 import get_db_client
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.user_bot_ratio import UserBotRatioRequest, UserBotRatioResponse

user_bot_ratio_router = APIRouter()


@user_bot_ratio_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=UserBotRatioResponse,
    summary="Get User Bot Ratio data",
    description="This indicator shows the number of users and bots (via api) connected to Bitmex and the ratio between them.",
    response_description="Request was successful",
)
async def fear_and_greed_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: UserBotRatioRequest = Depends(get_validator(UserBotRatioRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, db)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
