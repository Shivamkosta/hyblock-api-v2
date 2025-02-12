from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status, Request
import traceback
from typing import List
from src.app.controllers.orderbook import get_data
from src.app.core.logger import log_error
from src.app.schemas.orderbook import OBRequest, OBResponse

router = APIRouter()

@router.get(
    "/",
    status_code=status.HTTP_200_OK,
    response_model=List[OBResponse],
    summary="Get Bid Ask data",
    description="A bid (or limit buy) is a “passive” buyer who advertises the price and size they would like to buy at. An asks (or limit sell) is a “passive” seller who advertises the price and size they would like to sell at.",
    response_description="Request was successful"
)
async def handler(request: Request, background_tasks: BackgroundTasks, params: OBRequest = Depends()):
    try:
        return await get_data(request, params, background_tasks, aggregation_fields = ['bid', 'ask'])
    except HTTPException as e:
        log_error(f"Unexpected error: {e}\n{traceback.format_exc()}")