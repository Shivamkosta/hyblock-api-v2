from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.fear_and_greed import get_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.fear_and_greed import FearAndGreed, FearAndGreedRequest

fear_and_greed_router = APIRouter()


@fear_and_greed_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[FearAndGreed],
    summary="Get Fear And Greed data",
    description="The Crypto Fear and Greed Index assigns a score ranging from 0 to 100, which gauges the sentiment surrounding Bitcoin, from extreme fear to extreme greed.",
    response_description="Request was successful",
)
async def fear_and_greed_handler(request: Request, background_tasks: BackgroundTasks, params: FearAndGreedRequest = Depends(get_validator(FearAndGreedRequest, is_multi_exchange=False))):
    try:
        params = params or Depends(get_validator(FearAndGreedRequest, is_multi_exchange=False))
        return await get_data(request, params, background_tasks)
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
