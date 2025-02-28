from fastapi import APIRouter

from src.app.api.v2.endpoints.indicators import bot_tracker, funding_rate, klines
from src.app.api.v2.endpoints.indicators.global_cvd import (
    anchored_cvd_router,
    buy_volume_router,
    sell_volume_router,
    volume_delta_router,
)
from src.app.api.v2.endpoints.indicators.limit_market_order import limit_market_routers
from src.app.api.v2.endpoints.indicators.orderbook import routers
from src.app.api.v2.endpoints.indicators.previous_level import previous_level_router

# from src.app.api.v2.endpoints.indicators.previous_level import previous_level_router
from src.app.api.v2.endpoints.indicators.slippage import slippage_router
from src.app.api.v2.endpoints.indicators.toc_pr import participation_ratio_router, transfer_of_contracts_router
from src.app.api.v2.endpoints.indicators.toptrader import (
    top_trader_acc_router,
    top_trader_pos_router,
)

router = APIRouter()


router.get("/ping")


def ping():
    return "success"


# Include endpoint routers
router.include_router(klines.router, prefix="/klines", tags=["Orderflow"])
router.include_router(buy_volume_router, prefix="/buyVolume", tags=["Orderflow"])
router.include_router(sell_volume_router, prefix="/sellVolume", tags=["Orderflow"])
router.include_router(volume_delta_router, prefix="/volumeDelta", tags=["Orderflow"])
router.include_router(anchored_cvd_router, prefix="/anchoredCVD", tags=["Orderflow"])

router.include_router(funding_rate.router, prefix="/fundingRate", tags=["Funding Rate"])


router.include_router(top_trader_acc_router, prefix="/topTraderAccounts", tags=["Longs & Shorts"])
router.include_router(top_trader_pos_router, prefix="/topTraderPositions", tags=["Longs & Shorts"])


router.include_router(routers["bid_ask"], prefix="/bidAsk", tags=["Orderbook"])
router.include_router(routers["bid_ask_ratio"], prefix="/bidAskRatio", tags=["Orderbook"])
router.include_router(routers["bid_ask_delta"], prefix="/bidAskDelta", tags=["Orderbook"])
router.include_router(routers["bid_ask_ratio_diff"], prefix="/bidAskRatioDiff", tags=["Orderbook"])
router.include_router(routers["combined_book"], prefix="/combinedBook", tags=["Orderbook"])
router.include_router(routers["asks_increase_decrease"], prefix="/asksIncreaseDecrease", tags=["Orderbook"])
router.include_router(routers["bids_increase_decrease"], prefix="/bidsIncreaseDecrease", tags=["Orderbook"])
router.include_router(routers["bid_ask_spread"], prefix="/bidsAskSpread", tags=["Orderbook"])


router.include_router(bot_tracker.router, prefix="/botTracker", tags=["Orderflow"])
router.include_router(slippage_router, prefix="/slippage", tags=["Orderflow"])
router.include_router(transfer_of_contracts_router, prefix="/transferofcontracts", tags=["Orderflow"])
router.include_router(participation_ratio_router, prefix="/participationratio", tags=["Orderflow"])
router.include_router(limit_market_routers["market_order_count"], prefix="/marketOrderCount", tags=["Orderflow"])
router.include_router(limit_market_routers["market_order_avg_size"], prefix="/marketOrderAverageSize", tags=["Orderflow"])
router.include_router(limit_market_routers["limit_order_count"], prefix="/limitOrderCount", tags=["Orderflow"])
router.include_router(limit_market_routers["limit_order_avg_size"], prefix="/limitOrderAverageSize", tags=["Orderflow"])
router.include_router(previous_level_router["previous_day_level"], prefix="/pdLevels", tags=["Orderflow"])
router.include_router(previous_level_router["previous_week_level"], prefix="/pwLevels", tags=["Orderflow"])
router.include_router(previous_level_router["previous_mon_level"], prefix="/pmLevels", tags=["Orderflow"])

router.include_router(bot_tracker.router, prefix="/botTracker", tags=["Orderflow"])
router.include_router(limit_market_routers["market_order_count"], prefix="/marketOrderCount", tags=["Orderflow"])
router.include_router(limit_market_routers["market_order_avg_size"], prefix="/marketOrderAverageSize", tags=["Orderflow"])
router.include_router(limit_market_routers["limit_order_count"], prefix="/limitOrderCount", tags=["Orderflow"])
router.include_router(limit_market_routers["limit_order_avg_size"], prefix="/limitOrderAverageSize", tags=["Orderflow"])
router.include_router(previous_level_router["previous_day_level"], prefix="/pdLevels", tags=["Orderflow"])
router.include_router(previous_level_router["previous_week_level"], prefix="/pwLevels", tags=["Orderflow"])
router.include_router(previous_level_router["previous_mon_level"], prefix="/pmLevels", tags=["Orderflow"])
