from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorClient

from src.app.controllers.indicators.trader_sentiment_gap import get_data
from src.app.core.database1 import get_db_client
from src.app.core.utilities.exception_helper import raise_http_exception
from src.app.core.utilities.validator_helper import get_validator
from src.app.schemas.indicators.trader_sentiment_gap import TraderSentimentGapRequest, TraderSentimentGapResponse

trader_sentiment_gap_router = APIRouter()


@trader_sentiment_gap_router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=TraderSentimentGapResponse,
    summary="Get Trader Sentiment Gap data",
    description="Highlights the sentiment divergence between larger, more influential accounts and smaller retail accounts. Provides a measure of how positioning sentiment differs between these two groups, offering insights into whether they are aligned or moving in opposite directions. Helps identify potential behavioral patterns across different trader segments, revealing shifts in market sentiment that may not be immediately apparent from broader metrics.",
    response_description="Request was successful",
)
async def trader_sentiment_gap_handler(
    db: Annotated[AsyncIOMotorClient, Depends(get_db_client)],
    request: Request,
    background_tasks: BackgroundTasks,
    params: TraderSentimentGapRequest = Depends(get_validator(TraderSentimentGapRequest, is_multi_exchange=False)),
):
    try:
        return await get_data(request, params, background_tasks, db)
    except HTTPException:
        return raise_http_exception(status_code=500, error_code="INTERNAL_SERVER_ERROR", message="Interval Server Error")
