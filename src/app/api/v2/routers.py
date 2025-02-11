from fastapi import APIRouter

from src.app.api.v2.endpoints.indicators import (klines, global_cvd, funding_rate, orderbook)

# Create a router for version 1
router = APIRouter()

# Include endpoint routers
router.include_router(klines.router, prefix="/klines", tags=["Orderflow"])
router.include_router(global_cvd.router, prefix="/buyVolume", tags=["Orderflow"])

router.include_router(funding_rate.router, prefix="/fundingRate", tags=["Funding Rate"])
router.include_router(orderbook.router, prefix="/bidAsk", tags=["Orderbook"])
