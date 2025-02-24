from fastapi import APIRouter

from src.app.api.v2.endpoints.indicators import funding_rate, klines
from src.app.api.v2.endpoints.indicators.global_cvd import (
    anchored_cvd_router,
    buy_volume_router,
    sell_volume_router,
    volume_delta_router,
)
from src.app.api.v2.endpoints.indicators.orderbook import (
    asks_increase_decrease_ob_router,
    bid_ask_delta_ob_router,
    bid_ask_ob_router,
    bid_ask_ratio_diff_ob_router,
    bid_ask_ratio_ob_router,
    bid_ask_spread_ob_router,
    bids_increase_decrease_ob_router,
    combined_book_ob_router,
)

router = APIRouter()

# Include endpoint routers
router.include_router(klines.router, prefix="/klines", tags=["Orderflow"])
router.include_router(buy_volume_router, prefix="/buyVolume", tags=["Orderflow"])
router.include_router(sell_volume_router, prefix="/sellVolume", tags=["Orderflow"])
router.include_router(volume_delta_router, prefix="/volumeDelta", tags=["Orderflow"])
router.include_router(anchored_cvd_router, prefix="/anchoredCVD", tags=["Orderflow"])

router.include_router(funding_rate.router, prefix="/fundingRate", tags=["Funding Rate"])
router.include_router(bid_ask_ob_router, prefix="/bidAsk", tags=["Orderbook"])
router.include_router(
    bid_ask_ratio_ob_router, prefix="/bidAskRatio", tags=["Orderbook"]
)
router.include_router(
    bid_ask_delta_ob_router, prefix="/bidAskDelta", tags=["Orderbook"]
)
router.include_router(
    bid_ask_ratio_diff_ob_router, prefix="/bidAskRatioDiff", tags=["Orderbook"]
)
router.include_router(
    combined_book_ob_router, prefix="/combinedBook", tags=["Orderbook"]
)
router.include_router(
    asks_increase_decrease_ob_router, prefix="/asksIncreaseDecrease", tags=["Orderbook"]
)
router.include_router(
    bids_increase_decrease_ob_router, prefix="/bidsIncreaseDecrease", tags=["Orderbook"]
)
router.include_router(
    bid_ask_spread_ob_router, prefix="/bidsAskSpread", tags=["Orderbook"]
)
