from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status, Request

from src.app.controllers.user_bot_ratio import get_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.user_bot_ratio import UserBotRatio, UserBotRatioRequest

user_bot_ratio_router = APIRouter()


@user_bot_ratio_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[UserBotRatio],
    summary="Get User Bot Ratio data",
    description="This indicator shows the number of users and bots (via api) connected to Bitmex and the ratio between them.",
    response_description="Request was successful",
)
async def fear_and_greed_handler(request: Request, background_tasks: BackgroundTasks, params: UserBotRatioRequest = Depends(get_validator(UserBotRatioRequest, is_multi_exchange=False))):
    try:
        params = params or Depends(get_validator(UserBotRatioRequest, is_multi_exchange=False))
        return await get_data(request, params, background_tasks)
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
