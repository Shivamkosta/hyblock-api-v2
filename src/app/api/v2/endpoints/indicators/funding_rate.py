from typing import List

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status

from src.app.controllers.funding_rate import get_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.funding_rate import FundingRateRequest, FundingRateResponse

router = APIRouter()


@router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[FundingRateResponse],
    summary="Get Funding Rate data",
    description=(
        "Periodic payments between long and short traders to make "
        "perpetual futures price stay in sync with index (spot) price."
    ),
    response_description="Request was successful",
)
async def handler(
    background_tasks: BackgroundTasks,
    params: FundingRateRequest = Depends(
        get_validator(FundingRateRequest, is_multi_exchange=True)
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
