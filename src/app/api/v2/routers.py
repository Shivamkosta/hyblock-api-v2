from fastapi import APIRouter

from src.app.api.v2.endpoints.indicators import (klines, funding_rate, orderbook)
from src.app.api.v2.endpoints.indicators.global_cvd import buy_volume_router, sell_volume_router

router = APIRouter()

# Include endpoint routers
router.include_router(klines.router, prefix="/klines", tags=["Orderflow"])
router.include_router(buy_volume_router, prefix="/buyVolume", tags=["Orderflow"])
router.include_router(sell_volume_router, prefix="/sellVolume", tags=["Orderflow"])

router.include_router(funding_rate.router, prefix="/fundingRate", tags=["Funding Rate"])
router.include_router(orderbook.router, prefix="/bidAsk", tags=["Orderbook"])
