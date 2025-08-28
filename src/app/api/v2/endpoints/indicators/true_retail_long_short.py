from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.indicators.true_retail_long_short import get_data
from src.app.core.resource import Resources, get_resources
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.true_retail_long_short import TrueRetailLongShortRequest, TrueRetailLongShortResponse

true_retail_long_short_router = APIRouter()


@true_retail_long_short_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=TrueRetailLongShortResponse,
    summary="True Retail Long Short",
    description="This metric shows the percentage of retail accounts in long versus short positions, with each account equally contributing one vote, regardless of position size.",
    response_description="Request was successful",
)
async def top_trader_acc_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: TrueRetailLongShortRequest = Depends(get_validator(TrueRetailLongShortRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, resources)
    except HTTPException as e:
        print("Error1===============================>> this is shivam ")
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
