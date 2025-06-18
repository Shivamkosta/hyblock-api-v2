from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorClient

from src.app.controllers.data_availability import get_data
from src.app.core.database1 import get_db_client
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.schemas.data_availability import DataAvailability, DataAvailabilityRequest

data_availability = APIRouter()
HTTP_STATUS_UNPROCESSABLE_ENTITY = 422


@data_availability.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[DataAvailability],
    summary="Get Availability data",
    description="",
    response_description="Request was successful",
)
async def data_availability_handler(db: Annotated[AsyncIOMotorClient, Depends(get_db_client)], background_tasks: BackgroundTasks, params: DataAvailabilityRequest = Depends(DataAvailabilityRequest)):
    try:
        return await get_data(db, params, background_tasks)
    except HTTPException as e:
        if e.status_code == HTTP_STATUS_UNPROCESSABLE_ENTITY:
            raise raise_http_exception(status_code=HTTP_STATUS_UNPROCESSABLE_ENTITY, error_code="INVALID_INPUT", message=e.detail.get("message"))
        else:
            raise raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
