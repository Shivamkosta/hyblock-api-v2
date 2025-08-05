from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.indicators.global_accounts import get_data
from src.app.core.resource import Resources, get_resources
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.global_accounts import AnchoredGlobalAccountsRequest, AnchoredGlobalAccountsResponse, GlobalAccountRequest, GlobalAccountsResponse

global_accounts_router = APIRouter()


@global_accounts_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=GlobalAccountsResponse,
    summary="Get Global Accounts data",
    description="This measures the total number of accounts that are long or short on given exchange like Binance. So for example, if there are 1million accounts on Binance and 600k of them are net long, then the global accounts long% is 60% (and short% = 40%). Each account gets one 'vote'.",
    response_description="Request was successful",
)
async def global_accounts_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: GlobalAccountRequest = Depends(get_validator(GlobalAccountRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


anchored_global_accounts_router = APIRouter()


@anchored_global_accounts_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=AnchoredGlobalAccountsResponse,
    summary="Get Anchored Global Accounts data",
    description="Measures global accounts, anchored daily, 4-hourly, or hourly (UTC timezone), capturing the total number of Binance accounts holding long or short positions. Each account is counted as a single 'vote' to determine the percentage of accounts that are net long or net short. For example, if Binance has 1,000,000 active accounts and 600,000 are net long, the global accounts long percentage is 60%, and the short percentage is 40%. This endpoint provides insights into market sentiment and directional bias among Binance users.",
    response_description="Request was successful",
)
async def anchored_global_accounts_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: AnchoredGlobalAccountsRequest = Depends(get_validator(AnchoredGlobalAccountsRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
