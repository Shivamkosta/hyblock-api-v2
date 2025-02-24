from typing import List

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status

from src.app.controllers.klines import get_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.klines import KlineResponseModel, KlinesRequest

router = APIRouter()


@router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[KlineResponseModel],
    summary="Get Kline data",
    description="Candlestick price chart data. Open is the first price during the time period (candle), high is the highest price, low is the lowest price, and close is the last price.",
    response_description="Request was successful.",
)
async def handler(
    background_tasks: BackgroundTasks,
    params: KlinesRequest = Depends(
        get_validator(KlinesRequest, is_multi_exchange=False)
    ),
):
    try:
        return await get_data(params, background_tasks)
    except HTTPException:
        raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )
