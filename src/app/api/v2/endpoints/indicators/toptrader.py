from typing import List

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status

from src.app.controllers.toptrader import get_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.toptrader import BinanceTTResponse, TTRequest

top_trader_acc_binance_router = APIRouter()


@top_trader_acc_binance_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[BinanceTTResponse],
    summary="Get Binance Top Trader Account data",
    description="This measures the total number of top trader accounts that are long (or short) on Binance. Note, top traders do not necessarily mean the best traders or those with the highest profits, but rather Binance classifies top traders as accounts with the top20% in margin (or balance). This indicator is similar to Global Long Accounts with the only difference being that it focuses on the top 20% accounts.",
    response_description="Request was successful",
)
async def handler(
    background_tasks: BackgroundTasks,
    params: TTRequest = Depends(get_validator(TTRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(params, background_tasks)
    except HTTPException:
        raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )
