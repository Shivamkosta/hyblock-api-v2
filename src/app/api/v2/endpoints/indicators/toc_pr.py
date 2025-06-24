from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.indicators.toc_pr import get_data
from src.app.core.resource import Resources, get_resources
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.toc_pr import ParticipationRatioResponse, TOCPRRequest, TransferOfContractsResponse

transfer_of_contracts_router = APIRouter()


@transfer_of_contracts_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=TransferOfContractsResponse,
    summary="Get Transfer Of Contracts data",
    description="This metric captures the absolute difference between volume and open interest, highlighting the volume involved in contract transfers that do not alter the net open interest.",
    response_description="Request was successful",
)
async def toc_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: TOCPRRequest = Depends(
        get_validator(
            TOCPRRequest,
            is_multi_exchange=True,
        )
    ),
):
    try:
        return await get_data(request, params, background_tasks, resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


participation_ratio_router = APIRouter()


@participation_ratio_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=ParticipationRatioResponse,
    summary="Get Participation Ratio data",
    description="This metric indicates the percentage of volume attributed to net position openings by dividing OI Delta by Volume, showing the share of total volume represented by open interest changes.",
    response_description="Request was successful",
)
async def participation_ratio_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: TOCPRRequest = Depends(
        get_validator(
            TOCPRRequest,
            is_multi_exchange=True,
        )
    ),
):
    try:
        return await get_data(request, params, background_tasks, resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
