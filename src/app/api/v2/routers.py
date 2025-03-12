from fastapi import APIRouter

from src.app.api.v2.endpoints.indicators import bot_tracker, funding_rate, klines
from src.app.api.v2.endpoints.indicators.bvol_dvol import bvol_router, dvol_router
from src.app.api.v2.endpoints.indicators.fear_and_greed import fear_and_greed_router
from src.app.api.v2.endpoints.indicators.global_accounts import anchored_global_accounts_router, global_accounts_router
from src.app.api.v2.endpoints.indicators.global_cvd import anchored_cvd_router, buy_volume_router, sell_volume_router, volume_delta_router
from src.app.api.v2.endpoints.indicators.global_liquidation import global_liquidation_router
from src.app.api.v2.endpoints.indicators.global_net_long_short import anchored_cls_router, anchored_clsd_router, global_net_long_short_delta_router, global_net_long_short_router
from src.app.api.v2.endpoints.indicators.limit_market_order import limit_market_routers
from src.app.api.v2.endpoints.indicators.margin_lending_ratio import margin_lending_ratio_router
from src.app.api.v2.endpoints.indicators.open_interest import anchored_oi_delta_router, open_interest_delta_router, open_interest_router
from src.app.api.v2.endpoints.indicators.orderbook import routers
from src.app.api.v2.endpoints.indicators.p2p_premium import premium_p2p_router
from src.app.api.v2.endpoints.indicators.previous_level import previous_level_router
from src.app.api.v2.endpoints.indicators.slippage import slippage_router
from src.app.api.v2.endpoints.indicators.toc_pr import participation_ratio_router, transfer_of_contracts_router
from src.app.api.v2.endpoints.indicators.toptrader import top_trader_acc_router, top_trader_pos_router
from src.app.api.v2.endpoints.indicators.user_bot_ratio import user_bot_ratio_router
from src.app.api.v2.endpoints.indicators.whale_retail import anchored_whale_retail_router, whale_retail_router

router = APIRouter()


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


router.include_router(open_interest_router, prefix="/openInterest", tags=["Open Interest"])
router.include_router(open_interest_delta_router, prefix="/openInterestDelta", tags=["Open Interest"])
router.include_router(anchored_oi_delta_router, prefix="/anchoredOIDelta", tags=["Open Interest"])


router.include_router(bvol_router, prefix="/bvol", tags=["Options"])
router.include_router(dvol_router, prefix="/dvol", tags=["Options"])


router.include_router(margin_lending_ratio_router, prefix="/marginLendingRatio", tags=["Sentiment"])
router.include_router(fear_and_greed_router, prefix="/fearAndGreed", tags=["Sentiment"])
router.include_router(user_bot_ratio_router, prefix="/userBotRatio", tags=["Sentiment"])
router.include_router(premium_p2p_router, prefix="/stablecoinPremiumP2P", tags=["Sentiment"])


router.include_router(global_accounts_router, prefix="/globalAccounts", tags=["Longs & Shorts"])
router.include_router(anchored_global_accounts_router, prefix="/anchoredGlobalAccounts", tags=["Longs & Shorts"])
router.include_router(global_net_long_short_router, prefix="/netLongShort", tags=["Longs & Shorts"])
router.include_router(global_net_long_short_delta_router, prefix="/netLongShortDelta", tags=["Longs & Shorts"])
router.include_router(anchored_clsd_router, prefix="/anchoredCLSD", tags=["Longs & Shorts"])
router.include_router(anchored_cls_router, prefix="/anchoredCLS", tags=["Longs & Shorts"])
router.include_router(whale_retail_router, prefix="/whaleRetailDelta", tags=["Longs & Shorts"])
router.include_router(anchored_whale_retail_router, prefix="/anchoredWhaleRetailDelta", tags=["Longs & Shorts"])


router.include_router(global_liquidation_router, prefix="/liquidation", tags=["Liquidity"])


@router.get("/ping", summary="Health Check", operation_id="ping_health_check", tags=["System"])
async def ping():
    return "success"
