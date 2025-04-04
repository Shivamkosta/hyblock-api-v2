from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.true_retail_long_short import get_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.true_retail_long_short import TrueRetailLongShort, TrueRetailLongShortRequest

true_retail_long_short_router = APIRouter()


@true_retail_long_short_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[TrueRetailLongShort],
    summary="Get True Retail Long Short data",
    description="This metric shows the percentage of retail accounts in long versus short positions, with each account equally contributing one vote, regardless of position size.",
    response_description="Request was successful",
)
async def top_trader_acc_handler(request: Request, background_tasks: BackgroundTasks, params: TrueRetailLongShortRequest = Depends(get_validator(TrueRetailLongShortRequest, is_multi_exchange=False))):
    try:
        params = params or Depends(get_validator(TrueRetailLongShortRequest, is_multi_exchange=False))
        return await get_data(request, params, background_tasks)
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
