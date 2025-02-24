from typing import List

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    HTTPException,
    Request,
    status,
)

from src.app.controllers.toptrader import get_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.toptrader import TopTrader, TTRequest

top_trader_acc_router = APIRouter()


@top_trader_acc_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[TopTrader],
    summary="Get Top Trader Accounts data",
    description="This measures the total number of top trader accounts that are long (or short). Note, top traders do not necessarily mean the best traders or those with the highest profits, but rather classifies top traders as accounts with the top20% in margin. This indicator is similar to Global Long Accounts with the only difference being that it focuses on the top 20% accounts.",
    response_description="Request was successful",
)
async def top_trader_acc_handler(
    request: Request,
    background_tasks: BackgroundTasks,
    params: TTRequest = Depends(get_validator(TTRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks)
    except HTTPException:
        raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )


top_trader_pos_router = APIRouter()


@top_trader_pos_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[TopTrader],
    summary="Get Top Trader Positions data",
    description="This measures the total number of top trader positions that are long (or short). The key difference here is that instead of looking at accounts, it instead looks at positions.",
    response_description="Request was successful",
)
async def top_trader_pos_handler(
    request: Request,
    background_tasks: BackgroundTasks,
    params: TTRequest = Depends(get_validator(TTRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks)
    except HTTPException:
        raise_http_exception(
            status_code=400,
            error_code="INTERNAL_SERVER_ERROR",
            message="Interval Server Error",
        )
