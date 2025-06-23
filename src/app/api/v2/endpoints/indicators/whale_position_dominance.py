from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorClient

from src.app.controllers.indicators.whale_position_dominance import get_result
from src.app.core.database1 import get_db_client
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.whale_position_dominance import WhalePositionDominanceRequest, WhalePositionDominanceResponse

whale_position_dominance_router = APIRouter()


@whale_position_dominance_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=WhalePositionDominanceResponse,
    summary="Get Whale Position Dominance data",
    description="Evaluates the influence of larger positions in the market compared to broader account-level sentiment among prominent traders. Offers insights into whether larger positions are exerting outsized influence on the market relative to the overall positioning of significant accounts. Serves as a proxy for whale activity, helping users understand how concentrated larger positions are and whether they align with broader sentiment trends.",
    response_description="Request was successful",
)
async def whale_position_dominance_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    background_tasks: BackgroundTasks,
    params: WhalePositionDominanceRequest = Depends(get_validator(WhalePositionDominanceRequest, is_multi_exchange=False)),
):
    try:
        return await get_result(params, background_tasks, db)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
