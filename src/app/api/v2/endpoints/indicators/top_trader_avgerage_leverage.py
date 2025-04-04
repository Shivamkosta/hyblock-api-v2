from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.top_trader_avgerage_leverage import get_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.top_trader_avgerage_leverage import TopTraderAverageLeverageDelta, TopTraderAverageLeverageRequest, TopTraderAverageLeverageUsed

average_leverage_used_router = APIRouter()


@average_leverage_used_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[TopTraderAverageLeverageUsed],
    summary="Get Top Trader Average Leverage Used data",
    description="This metric shows the average leverage used in long and short positions by top traders, identified as those within the top percentage holding the largest open position values.",
    response_description="Request was successful",
)
async def average_leverage_used_handler(
    request: Request, background_tasks: BackgroundTasks, params: TopTraderAverageLeverageRequest = Depends(get_validator(TopTraderAverageLeverageRequest, is_multi_exchange=False))
):
    try:
        params = params or Depends(get_validator(TopTraderAverageLeverageRequest, is_multi_exchange=False))
        return await get_data(request, params, background_tasks)
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


average_leverage_delta_router = APIRouter()


@average_leverage_delta_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[TopTraderAverageLeverageDelta],
    summary="Get Top Trader Average Leverage Delta data",
    description="This metric captures the difference between the average leverage used in long and short positions by top traders, highlighting which side is utilizing more leverage.",
    response_description="Request was successful",
)
async def average_leverage_delta_handler(
    request: Request, background_tasks: BackgroundTasks, params: TopTraderAverageLeverageRequest = Depends(get_validator(TopTraderAverageLeverageRequest, is_multi_exchange=False))
):
    try:
        params = params or Depends(get_validator(TopTraderAverageLeverageRequest, is_multi_exchange=False))
        return await get_data(request, params, background_tasks)
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
