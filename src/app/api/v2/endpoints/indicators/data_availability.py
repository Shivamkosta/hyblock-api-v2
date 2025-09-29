from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.indicators.data_availability import get_data
from src.app.core.resource import Resources, get_resources
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.schemas.indicators.data_availability import DataAvailabilityRequest, DataAvailabilityResponse

data_availability = APIRouter()
HTTP_STATUS_UNPROCESSABLE_ENTITY = 422


@data_availability.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=DataAvailabilityResponse,
    summary="Availability",
    description="This is to help users programmatically check the availability range for any supported data stream. This allows to determine the earliest available date for historical data tied to a specific endpoint.",
    response_description="Request was successful",
)
async def data_availability_handler(
    request: Request, background_tasks: BackgroundTasks, resources: Annotated[Resources, Depends(get_resources)], params: DataAvailabilityRequest = Depends(DataAvailabilityRequest)
):
    try:
        return await get_data(request, background_tasks, params, resources)
    except HTTPException as e:
        if e.status_code == HTTP_STATUS_UNPROCESSABLE_ENTITY:
            raise raise_http_exception(status_code=HTTP_STATUS_UNPROCESSABLE_ENTITY, error_code="INVALID_INPUT", message=e.detail.get("message"))
        else:
            raise raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message=f"{e}")
