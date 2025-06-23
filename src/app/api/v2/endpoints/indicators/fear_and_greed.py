from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorClient

from src.app.controllers.indicators.fear_and_greed import get_data
from src.app.core.database1 import get_db_client
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.fear_and_greed import FearAndGreedRequest, FearAndGreedResponse

fear_and_greed_router = APIRouter()


@fear_and_greed_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=FearAndGreedResponse,
    summary="Get Fear And Greed data",
    description="The Crypto Fear and Greed Index assigns a score ranging from 0 to 100, which gauges the sentiment surrounding Bitcoin, from extreme fear to extreme greed.",
    response_description="Request was successful",
)
async def fear_and_greed_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: FearAndGreedRequest = Depends(get_validator(FearAndGreedRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, db)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
