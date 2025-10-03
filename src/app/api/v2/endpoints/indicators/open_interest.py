from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.indicators.open_interest import get_data
from src.app.core.resource import Resources, get_resources
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.open_interest import AnchoredOIDeltaRequest, AnchoredOIDeltaResponse, OpenInterestDeltaRequest, OpenInterestDeltaResponse, OpenInterestRequest, OpenInterestResponse

open_interest_router = APIRouter()


@open_interest_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=OpenInterestResponse,
    summary="Open Interest",
    description="Open Interest (OI) is the contracts (or positions) open (or outstanding) in the market.",
    response_description="Request was successful",
)
async def open_interest_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: OpenInterestRequest = Depends(get_validator(OpenInterestRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


open_interest_delta_router = APIRouter()


@open_interest_delta_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=OpenInterestDeltaResponse,
    summary="Open Interest Delta",
    description="Change in open interest over a specific time period.",
    response_description="Request was successful",
)
async def open_interest_delta_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: OpenInterestDeltaRequest = Depends(get_validator(OpenInterestDeltaRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")


anchored_oi_delta_router = APIRouter()


@anchored_oi_delta_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=AnchoredOIDeltaResponse,
    summary="Anchored OI Delta",
    description="Measures Open Interest Delta (OIDelta) anchored daily, 4-hourly, or hourly (UTC timezone), offering comparative insights into open interest changes against prior periods.",
    response_description="Request was successful",
)
async def anchored_oi_delta_handler(
    resources: Annotated[Resources, Depends(get_resources)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: AnchoredOIDeltaRequest = Depends(get_validator(AnchoredOIDeltaRequest, is_multi_exchange=True)),
):
    try:
        return await get_data(request, params, background_tasks, resources)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
