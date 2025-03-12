from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.whale_retail import get_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.whale_retail import AnchoredWhaleRetailDelta, AnchoredWhaleRetailRequest, WhaleRetailDelta, WhaleRetailRequest

whale_retail_router = APIRouter()


@whale_retail_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[WhaleRetailDelta],
    summary="Get Whale Retail Delta data",
    description="This is the difference between top trader positions long% ('whales') and global accounts long% ('retail').",
    response_description="Request was successful",
)
async def whale_retail_handler(request: Request, background_tasks: BackgroundTasks, params: WhaleRetailRequest = Depends(get_validator(WhaleRetailRequest, is_multi_exchange=False))):
    try:
        return await get_data(request, params, background_tasks)
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


anchored_whale_retail_router = APIRouter()


@anchored_whale_retail_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[AnchoredWhaleRetailDelta],
    summary="Get Anchored Whale Retail Delta data",
    description="It resets at the start of the anchor period. and then take the cumulative sum from there.",
    response_description="Request was successful",
)
async def anchored_whale_retail_handler(
    request: Request, background_tasks: BackgroundTasks, params: AnchoredWhaleRetailRequest = Depends(get_validator(AnchoredWhaleRetailRequest, is_multi_exchange=False))
):
    try:
        return await get_data(request, params, background_tasks)
    except HTTPException:
        raise_http_exception(status_code=400, error_code="INTERNAL_SERVER_ERROR", message="Internal Server Error")
