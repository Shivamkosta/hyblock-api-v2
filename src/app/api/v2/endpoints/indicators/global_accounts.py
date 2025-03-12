from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.global_accounts import get_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.global_accounts import AnchoredGlobalAccounts, AnchoredGlobalAccountsRequest, GlobalAccountRequest, GlobalAccounts

global_accounts_router = APIRouter()


@global_accounts_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[GlobalAccounts],
    summary="Get Global Accounts data",
    description="",
    response_description="Request was successful",
)
async def global_accounts_handler(request: Request, background_tasks: BackgroundTasks, params: GlobalAccountRequest = Depends(get_validator(GlobalAccountRequest, is_multi_exchange=False))):
    try:
        params = params or Depends(get_validator(GlobalAccountRequest, is_multi_exchange=False))
        return await get_data(request, params, background_tasks)
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


anchored_global_accounts_router = APIRouter()


@anchored_global_accounts_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[AnchoredGlobalAccounts],
    summary="Get Anchored Global Accounts data",
    description="This measures the total number of accounts that are long or short on Binance in respect of an anchored period (i.e. daily/4hourly/hourly). It resets at the start of the anchor period. and then take the cumulative sum from there. so if long% at the start of the day is 67% and goes to 73% end of day, then goes to 65% the next day. the anchor on day 1 would go from 0 to 13 and on day2 would go from 0 to -8.",
    response_description="Request was successful",
)
async def anchored_global_accounts_handler(
    request: Request, background_tasks: BackgroundTasks, params: AnchoredGlobalAccountsRequest = Depends(get_validator(AnchoredGlobalAccountsRequest, is_multi_exchange=False))
):
    try:
        params = params or Depends(get_validator(AnchoredGlobalAccountsRequest, is_multi_exchange=False))
        return await get_data(request, params, background_tasks)
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
