from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.bot_tracker import get_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.bot_tracker import BotTracker, BotTrackerRequest

router = APIRouter()


@router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[BotTracker],
    summary="Get Bot Tracker data",
    description="This indicator detects potential bot activity by tracking unique order sizes that repeat frequently within short time frames. For instance, if a market order of size $57,889 appears five times in one minute, it is flagged as bot activity.",
    response_description="Request was successful",
)
async def bot_racker_handler(request: Request, background_tasks: BackgroundTasks, params: BotTrackerRequest = Depends(get_validator(BotTrackerRequest, is_multi_exchange=True))):
    try:
        params = params or Depends(get_validator(BotTrackerRequest, is_multi_exchange=True))
        return await get_data(request, params, background_tasks)
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
