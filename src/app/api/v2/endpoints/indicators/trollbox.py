from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorClient

from src.app.controllers.indicators.trollbox import get_data
from src.app.core.database1 import get_db_client
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.trollbox import TrollBoxRequest, TrollBoxResponse

trollbox_router = APIRouter()


@trollbox_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=TrollBoxResponse,
    summary="Get Trollbox data",
    description="The long and short positions posted in the Bitmex chat (trollbox) that are real positions verified by Bitmex. This is aggregated across all users or filtered on a specific user.",
    response_description="Request was successful",
)
async def trollbox_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: TrollBoxRequest = Depends(get_validator(TrollBoxRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, db)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
