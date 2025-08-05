from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from src.app.controllers.tools.profiles_tool.profiles_tool import get_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.tools.profiles_tool import ProfilesToolRequest, ProfileToolResponseWrapper

profiles_tool_router = APIRouter()


# Generic handler factory
def create_profile_handler(router: APIRouter, request_model: type(BaseModel), summary: str, description: str):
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
        params: request_model = Depends(get_validator(request_model, is_multi_exchange=False)),
    ):
        try:
            return await get_data(params)
        except HTTPException:
            return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Internal Server Error")


create_profile_handler(
    router=profiles_tool_router,
    request_model=ProfilesToolRequest,
    summary="Get Profiles Tool Data",
    description="Profiles Tools take the concept of volume profile analysis to the next level by incorporating additional data such as volume delta, open interest, and liquidations. This type of graph helps you understand the distribution of trading activity over different price levels, providing insights into where significant buying and selling pressures exist.",
)
