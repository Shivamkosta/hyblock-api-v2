from typing import TypeVar

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from pydantic import BaseModel

from src.app.controllers.tools.profiles_tool.profiles_tool import get_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.tools.profiles_tool import ProfilesToolRequest, ProfileToolResponseWrapper

T = TypeVar("T", bound=BaseModel)

profiles_tool_router = APIRouter()


# Generic handler factory
def create_profile_handler(router: APIRouter, request_model: type[T], summary: str, description: str):
    @router.get(
        "",
        status_code=status.HTTP_200_OK,
        response_model=ProfileToolResponseWrapper,
        response_model_exclude_none=True,
        summary=summary,
        description=description,
        response_description="Request was successful",
    )
    async def profile_handler(
        request: Request,
        background_tasks: BackgroundTasks,
        params: T = Depends(get_validator(request_model, is_multi_exchange=False)),
    ):
        try:
            return await get_data(request, background_tasks, params)
        except HTTPException as e:
            return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message=f"{e}")


create_profile_handler(
    router=profiles_tool_router,
    request_model=ProfilesToolRequest,
    summary="Profiles Tool Data",
    description="Profiles Tools take the concept of volume profile analysis to the next level by incorporating additional data such as volume delta, open interest, and liquidations. This type of graph helps you understand the distribution of trading activity over different price levels, providing insights into where significant buying and selling pressures exist.",
)
