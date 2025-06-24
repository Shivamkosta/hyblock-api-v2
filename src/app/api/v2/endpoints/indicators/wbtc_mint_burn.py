from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.indicators.wbtc_mint_burn import get_data
from src.app.core.resource import Resources, get_resources
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.wbtc_mint_burn import WBTCMintBurnRequest, WBTCMintBurnResponse

wbtc_mint_burn_router = APIRouter()


@wbtc_mint_burn_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=WBTCMintBurnResponse,
    summary="Get WBTC Mint Burn data",
    description="Wrapped Bitcoin (WBTC) is an ERC20 token backed 1:1 with Bitcoin. Track when wBTC is minted (btc is exchanged to create wBTC) and burned (wBTC is swapped back for BTC) across a variety of members (approved entities).",
    response_description="Request was successful",
)
async def wbtc_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: WBTCMintBurnRequest = Depends(get_validator(WBTCMintBurnRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
