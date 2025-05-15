from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from src.app.controllers.catalog import get_data
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.schemas.catalog import CatalogRequest, CatalogResponse

catalog_router = APIRouter()


@catalog_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=CatalogResponse,
    summary="Get Catalog data",
    description="List of supported symbols, endpoinNames, and exchanges.",
    response_description="Request was successful.",
)
async def handler(request: Request, background_tasks: BackgroundTasks, params: CatalogRequest = Depends(CatalogRequest)):
    try:
        return await get_data(request, params, background_tasks)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
