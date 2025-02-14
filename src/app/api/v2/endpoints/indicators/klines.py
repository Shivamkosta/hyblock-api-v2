import traceback

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status, Request
from typing import List, TypeVar, Type

from pydantic import ValidationError, BaseModel
from starlette.responses import JSONResponse

from src.app.controllers.klines import get_data
from src.app.core.logger import log_error
from src.app.core.utilities.catalog_loader import CatalogLoader
from src.app.core.utilities.data_helper import validate_exchange_and_coin, validate_request
from src.app.schemas.klines import KlinesRequest, KlineResponseModel

router = APIRouter()

from fastapi import Depends, HTTPException, Request
from fastapi.responses import JSONResponse

T = TypeVar("T", bound=BaseModel)

def validate_klines_request(request: Request, params: T) -> T:
    """Extract exchange info, validate exchange & coin, and return enriched request model."""
    try:
        # Extract exchange-specific data
        api_name = request.url.path.strip("/").split("/")[1]
        print(api_name)
        exchange_coin_info = CatalogLoader.get_catalog(api_name)

        # Validate exchange and coin
        validate_res = validate_exchange_and_coin(params, exchange_coin_info, is_multi_exchange=False)

        # Return updated params
        params.exchange = validate_res['exchange']
        params.coin = validate_res['coin']
        return params

    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e))

# Wrapper to enforce type for FastAPI's Depends
def get_validator(model: Type[T]):
    def validator(request: Request, params: model = Depends()) -> model:
        return  validate_klines_request(request, params)
    return validator


@router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[KlineResponseModel],
    summary="Get Kline data",
    description="Candlestick price chart data. Open is the first price during the time period (candle), high is the highest price, low is the lowest price, and close is the last price.",
    response_description="Request was successful."
)
async def handler(background_tasks: BackgroundTasks, params: KlinesRequest = Depends(get_validator(KlinesRequest))):
    try:
        print(params)
        return await get_data(params, background_tasks)
    except ValidationError as e:
        return JSONResponse(status_code=422, content={"detail": e})
    except HTTPException as e:
        log_error(f"Unexpected error: {e}\n{traceback.format_exc()}")
        return JSONResponse(status_code=e.status_code, content={"detail": e.detail})