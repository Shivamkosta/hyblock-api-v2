from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.indicators.leaderboard import get_data
from src.app.core.resource import Resources, get_resources
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.leaderboard import LeaderboardNotionalProfitResponse, LeaderBoardRequest, LeaderboardROEProfitResponse

leaderboard_notional_router = APIRouter()


@leaderboard_notional_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=LeaderboardNotionalProfitResponse,
    summary="Leaderboard Notional Profit",
    description="The Bitmex Notional Leaderboard show the most profitable all-time traders on BitMEX in terms of notional value (only active and verified accounts are included). Unless a user has chosen to display their real name, an account pseudonym is used.",
    response_description="Request was successful",
)
async def leaderboard_notional_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: LeaderBoardRequest = Depends(get_validator(LeaderBoardRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


leaderboard_roe_router = APIRouter()


@leaderboard_roe_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=LeaderboardROEProfitResponse,
    summary="Leaderboard ROE Profit",
    description="The Bitmex ROE Leaderboard show the most profitable all-time traders on BitMEX in terms of ROE or return on equity (only active and verified accounts are included). Unless a user has chosen to display their real name, an account pseudonym is used.",
    response_description="Request was successful",
)
async def leaderboard_roe_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: LeaderBoardRequest = Depends(get_validator(LeaderBoardRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
