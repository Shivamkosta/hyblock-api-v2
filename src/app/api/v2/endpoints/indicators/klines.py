import traceback

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status, Request
from typing import List
from src.app.controllers.klines import get_data
from src.app.core.logger import log_error
from src.app.schemas.klines import KlinesRequest, KlineResponseModel

router = APIRouter()

@router.get(
    "/",
    status_code=status.HTTP_200_OK,
    response_model=List[KlineResponseModel],
    summary="Get Kline data",
    description="Candlestick price chart data. Open is the first price during the time period (candle), high is the highest price, low is the lowest price, and close is the last price.",
    response_description="The Kline data for the requested coin and timeframe."
)
async def handler(background_tasks: BackgroundTasks, params: KlinesRequest = Depends()):
    try:
        response = await get_data(params, background_tasks)
        return response
    except HTTPException as e:
        log_error(f"Unexpected error: {e}\n{traceback.format_exc()}")
