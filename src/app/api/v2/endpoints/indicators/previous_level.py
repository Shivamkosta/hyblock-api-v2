from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorClient

from src.app.controllers.previous_level import get_data
from src.app.core.database1 import get_db_client
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.previous_level import PreviousLevelRequest, PreviousLevelResponse

# Define route metadata to avoid repetition
route_configs = [
    ("previous_day_level", "Get Previous Day Level data", PreviousLevelResponse, ["pdOpen", "pdHigh", "pdLow", "pdEq"]),
    ("previous_week_level", "Get Previous Week Level data", PreviousLevelResponse, ["pdOpen", "pdHigh", "pdLow", "pdEq"]),
    ("previous_mon_level", "Get Previous Month Level data", PreviousLevelResponse, ["pdOpen", "pdHigh", "pdLow", "pdEq"]),
]

# Dictionary to store routers
previous_level_router = {}


def create_router(name: str, summary: str, response_model: PreviousLevelResponse, aggregation_fields: list):
    """Create and return an APIRouter with a dynamically generated handler."""
    router = APIRouter()

    @router.get("", status_code=status.HTTP_200_OK, response_model=response_model, summary=summary, response_description="Request was successful")
    async def previous_level_handler(
        db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
        request: Request,
        background_tasks: BackgroundTasks,
        params: PreviousLevelRequest = Depends(get_validator(PreviousLevelRequest, is_multi_exchange=False)),
    ):
        try:
            return await get_data(db, request, params, background_tasks, aggregation_fields)
        except HTTPException:
            return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Internal Server Error")

    previous_level_router[name] = router


# Generate routers dynamically
for route in route_configs:
    create_router(*route)
