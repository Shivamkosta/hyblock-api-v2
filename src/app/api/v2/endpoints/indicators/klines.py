import traceback

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from typing import List

from pydantic import ValidationError
from starlette.responses import JSONResponse

from src.app.controllers.klines import get_data
from src.app.core.logger import log_error
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.klines import KlinesRequest, KlineResponseModel

router = APIRouter()

@router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=List[KlineResponseModel],
    summary="Get Kline data",
    description="Candlestick price chart data. Open is the first price during the time period (candle), high is the highest price, low is the lowest price, and close is the last price.",
    response_description="Request was successful."
)

async def handler(background_tasks: BackgroundTasks, params: KlinesRequest = Depends(get_validator(KlinesRequest, is_multi_exchange=False))):
    try:
        return await get_data(params, background_tasks)
    except ValidationError as e:
        return JSONResponse(status_code=422, content={"detail": e})
    except HTTPException as e:
        log_error(f"Unexpected error: {e}\n{traceback.format_exc()}")
        return JSONResponse(status_code=e.status_code, content={"detail": e.detail})