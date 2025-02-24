from fastapi import APIRouter

from src.app.api.v2.endpoints.indicators import funding_rate, klines
from src.app.api.v2.endpoints.indicators.global_cvd import (
    anchored_cvd_router,
    buy_volume_router,
    sell_volume_router,
    volume_delta_router,
)
from src.app.api.v2.endpoints.indicators.orderbook import routers

router = APIRouter()

# Include endpoint routers
router.include_router(klines.router, prefix="/klines", tags=["Orderflow"])
router.include_router(buy_volume_router, prefix="/buyVolume", tags=["Orderflow"])
router.include_router(sell_volume_router, prefix="/sellVolume", tags=["Orderflow"])
router.include_router(volume_delta_router, prefix="/volumeDelta", tags=["Orderflow"])
router.include_router(anchored_cvd_router, prefix="/anchoredCVD", tags=["Orderflow"])

router.include_router(funding_rate.router, prefix="/fundingRate", tags=["Funding Rate"])

router.include_router(routers["bid_ask"])
router.include_router(routers["bid_ask_ratio"])
router.include_router(routers["bid_ask_delta"])
router.include_router(routers["bid_ask_ratio_diff"])
router.include_router(routers["combined_book"])
router.include_router(routers["asks_increase_decrease"])
router.include_router(routers["bids_increase_decrease"])
router.include_router(routers["bid_ask_spread"])
