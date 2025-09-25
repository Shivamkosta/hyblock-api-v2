from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.indicators.catalog import get_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.schemas.indicators.catalog import CatalogRequest, CatalogResponse

HTTP_STATUS_UNPROCESSABLE_ENTITY = 422

catalog_router = APIRouter()


@catalog_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=CatalogResponse,
    summary="Catalog",
    description="List of supported symbols, endpoinNames, and exchanges.",
    response_description="Request was successful.",
)
async def handler(request: Request, background_tasks: BackgroundTasks, params: CatalogRequest = Depends(CatalogRequest)):
    try:
        return await get_data(request, background_tasks, params)
    except HTTPException as e:
        if e.status_code == HTTP_STATUS_UNPROCESSABLE_ENTITY:
            raise raise_http_exception(status_code=HTTP_STATUS_UNPROCESSABLE_ENTITY, error_code="INVALID_INPUT", message=e.detail.get("message"))
        else:
            raise raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
