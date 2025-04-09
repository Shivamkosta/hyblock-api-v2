from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.margin_lending_ratio import get_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.margin_lending_ratio import MarginLendingRatio, MarginLendingRatioRequest

margin_lending_ratio_router = APIRouter()


@margin_lending_ratio_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[MarginLendingRatio],
    summary="Get Margin Lending Ratio data",
    description="This indicator shows the ratio of cumulative data value between BTC/USDT leverage quote currency (USDT) and underlying asset (BTC) over a given period of time.",
    response_description="Request was successful",
)
async def margin_lending_ratio_handler(
    request: Request, background_tasks: BackgroundTasks, params: MarginLendingRatioRequest = Depends(get_validator(MarginLendingRatioRequest, is_multi_exchange=False))
):
    try:
        params = params or Depends(get_validator(MarginLendingRatioRequest, is_multi_exchange=False))
        return await get_data(request, params, background_tasks)
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
