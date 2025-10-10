from fastapi import APIRouter

from src.app.api.v2.endpoints.indicators import bot_tracker, funding_rate, klines
from src.app.api.v2.endpoints.indicators.bvol_dvol import bvol_router, dvol_router
from src.app.api.v2.endpoints.indicators.catalog import catalog_router
from src.app.api.v2.endpoints.indicators.data_availability import data_availability
from src.app.api.v2.endpoints.indicators.fear_and_greed import fear_and_greed_router
from src.app.api.v2.endpoints.indicators.global_accounts import anchored_global_accounts_router, global_accounts_router
from src.app.api.v2.endpoints.indicators.global_cvd import buy_volume_router, sell_volume_router, volume_delta_router
from src.app.api.v2.endpoints.indicators.global_liquidation import global_liquidation_router
from src.app.api.v2.endpoints.indicators.global_net_long_short import anchored_cls_router, anchored_clsd_router, global_net_long_short_delta_router, global_net_long_short_router
from src.app.api.v2.endpoints.indicators.global_orderbook import (
    global_asks_increase_decrease_router,
    global_bid_ask_delta_router,
    global_bid_ask_ratio_diff_router,
    global_bid_ask_ratio_router,
    global_bid_ask_router,
    global_bids_increase_decrease_router,
    global_combined_book_router,
)
from src.app.api.v2.endpoints.indicators.leaderboard import leaderboard_notional_router, leaderboard_roe_router
from src.app.api.v2.endpoints.indicators.limit_market_order import limit_market_routers
from src.app.api.v2.endpoints.indicators.liquidation_levels import (
    anchored_liq_levels_count_delta_router,
    anchored_liq_levels_size_delta_router,
)
from src.app.api.v2.endpoints.indicators.liquidation_levels_trading_view import liquidation_levels_tv
from src.app.api.v2.endpoints.indicators.margin_lending_ratio import margin_lending_ratio_router
from src.app.api.v2.endpoints.indicators.open_interest import open_interest_delta_router, open_interest_router
from src.app.api.v2.endpoints.indicators.orderbook import (
    asks_increase_decrease_router,
    bid_ask_delta_router,
    bid_ask_ratio_diff_router,
    bid_ask_ratio_router,
    bid_ask_router,
    bid_ask_spread_router,
    bids_increase_decrease_router,
    combined_book_router,
)
from src.app.api.v2.endpoints.indicators.p2p_premium import premium_p2p_router
from src.app.api.v2.endpoints.indicators.previous_level import previous_day_level_router, previous_month_level_router, previous_week_level_router
from src.app.api.v2.endpoints.indicators.slippage import slippage_router
from src.app.api.v2.endpoints.indicators.toc_pr import participation_ratio_router, transfer_of_contracts_router
from src.app.api.v2.endpoints.indicators.top_trader_avgerage_leverage import average_leverage_delta_router, average_leverage_used_router
from src.app.api.v2.endpoints.indicators.toptrader import anchored_top_trader_acc_router, anchored_top_trader_pos_router, top_trader_acc_router, top_trader_pos_router
from src.app.api.v2.endpoints.indicators.trader_sentiment_gap import trader_sentiment_gap_router
from src.app.api.v2.endpoints.indicators.true_retail_long_short import true_retail_long_short_router
from src.app.api.v2.endpoints.indicators.user_bot_ratio import user_bot_ratio_router
from src.app.api.v2.endpoints.indicators.wbtc_mint_burn import wbtc_mint_burn_router
from src.app.api.v2.endpoints.indicators.whale_position_dominance import whale_position_dominance_router
from src.app.api.v2.endpoints.indicators.whale_retail import anchored_whale_retail_router, whale_retail_router
from src.app.api.v2.endpoints.tools.liquidation_heatmap import liquidation_heatmap_router
from src.app.api.v2.endpoints.tools.liquidation_level_tool import cumulative_liq_level_router, liquidation_levels_router
from src.app.api.v2.endpoints.tools.position_heatmap import position_heatmap_router
from src.app.api.v2.endpoints.tools.profiles_tool import profiles_tool_router

router = APIRouter()


# Include endpoint routers
router.include_router(klines.router, prefix="/klines", tags=["Orderflow"])
router.include_router(buy_volume_router, prefix="/buyVolume", tags=["Orderflow"])
router.include_router(sell_volume_router, prefix="/sellVolume", tags=["Orderflow"])
router.include_router(volume_delta_router, prefix="/volumeDelta", tags=["Orderflow"])
# router.include_router(anchored_cvd_router, prefix="/anchoredCVD", tags=["Orderflow"])

router.include_router(funding_rate.router, prefix="/fundingRate", tags=["Funding Rate"])


router.include_router(top_trader_acc_router, prefix="/topTraderAccounts", tags=["Longs & Shorts"])
router.include_router(top_trader_pos_router, prefix="/topTraderPositions", tags=["Longs & Shorts"])
router.include_router(anchored_top_trader_acc_router, prefix="/anchoredTopTraderAccounts", tags=["Longs & Shorts"])
router.include_router(anchored_top_trader_pos_router, prefix="/anchoredTopTraderPositions", tags=["Longs & Shorts"])

router.include_router(bid_ask_router, prefix="/bidAsk", tags=["Orderbook"])
router.include_router(bid_ask_ratio_router, prefix="/bidAskRatio", tags=["Orderbook"])
router.include_router(bid_ask_delta_router, prefix="/bidAskDelta", tags=["Orderbook"])
router.include_router(bid_ask_ratio_diff_router, prefix="/bidAskRatioDiff", tags=["Orderbook"])
router.include_router(bid_ask_spread_router, prefix="/bidsAskSpread", tags=["Orderbook"])
router.include_router(combined_book_router, prefix="/combinedBook", tags=["Orderbook"])
router.include_router(bids_increase_decrease_router, prefix="/bidsIncreaseDecrease", tags=["Orderbook"])
router.include_router(asks_increase_decrease_router, prefix="/asksIncreaseDecrease", tags=["Orderbook"])

router.include_router(global_bid_ask_router, prefix="/globalBidAsk", tags=["Hyblock"])
router.include_router(global_bid_ask_ratio_router, prefix="/globalBidAskRatio", tags=["Hyblock"])
router.include_router(global_combined_book_router, prefix="/globalCombinedBook", tags=["Hyblock"])
router.include_router(global_bid_ask_delta_router, prefix="/globalBidAskDelta", tags=["Hyblock"])
router.include_router(global_bid_ask_ratio_diff_router, prefix="/globalBidAskRatioIncreaseDecrease", tags=["Hyblock"])
router.include_router(global_bids_increase_decrease_router, prefix="/globalBidsIncreaseDecrease", tags=["Hyblock"])
router.include_router(global_asks_increase_decrease_router, prefix="/globalAsksIncreaseDecrease", tags=["Hyblock"])


router.include_router(bot_tracker.router, prefix="/botTracker", tags=["Orderflow"])
router.include_router(slippage_router, prefix="/slippage", tags=["Orderflow"])
router.include_router(transfer_of_contracts_router, prefix="/transferOfContracts", tags=["Orderflow"])
router.include_router(participation_ratio_router, prefix="/participationRatio", tags=["Orderflow"])
router.include_router(limit_market_routers["market_order_count"], prefix="/marketOrderCount", tags=["Orderflow"])
router.include_router(limit_market_routers["market_order_avg_size"], prefix="/marketOrderAverageSize", tags=["Orderflow"])
router.include_router(limit_market_routers["limit_order_count"], prefix="/limitOrderCount", tags=["Orderflow"])
router.include_router(limit_market_routers["limit_order_avg_size"], prefix="/limitOrderAverageSize", tags=["Orderflow"])
router.include_router(previous_day_level_router, prefix="/pdLevels", tags=["Orderflow"])
router.include_router(previous_week_level_router, prefix="/pwLevels", tags=["Orderflow"])
router.include_router(previous_month_level_router, prefix="/pmLevels", tags=["Orderflow"])


router.include_router(open_interest_router, prefix="/openInterest", tags=["Open Interest"])
router.include_router(open_interest_delta_router, prefix="/openInterestDelta", tags=["Open Interest"])
# router.include_router(anchored_oi_delta_router, prefix="/anchoredOIDelta", tags=["Open Interest"])


router.include_router(bvol_router, prefix="/bvol", tags=["Options"])
router.include_router(dvol_router, prefix="/dvol", tags=["Options"])


router.include_router(margin_lending_ratio_router, prefix="/marginLendingRatio", tags=["Sentiment"])
router.include_router(fear_and_greed_router, prefix="/fearAndGreed", tags=["Sentiment"])
router.include_router(user_bot_ratio_router, prefix="/userBotRatio", tags=["Sentiment"])
router.include_router(premium_p2p_router, prefix="/stablecoinPremiumP2P", tags=["Sentiment"])
router.include_router(leaderboard_notional_router, prefix="/leaderboardNotionalProfit", tags=["Sentiment"])
router.include_router(leaderboard_roe_router, prefix="/leaderboardROEProfit", tags=["Sentiment"])
router.include_router(wbtc_mint_burn_router, prefix="/wbtcMintBurn", tags=["Sentiment"])
# router.include_router(trollbox_router, prefix="/trollbox", tags=["Sentiment"])


router.include_router(global_accounts_router, prefix="/globalAccounts", tags=["Longs & Shorts"])
router.include_router(anchored_global_accounts_router, prefix="/anchoredGlobalAccounts", tags=["Longs & Shorts"])
router.include_router(global_net_long_short_router, prefix="/netLongShort", tags=["Longs & Shorts"])
router.include_router(global_net_long_short_delta_router, prefix="/netLongShortDelta", tags=["Longs & Shorts"])
router.include_router(anchored_clsd_router, prefix="/anchoredCLSD", tags=["Longs & Shorts"])
router.include_router(anchored_cls_router, prefix="/anchoredCLS", tags=["Longs & Shorts"])
router.include_router(whale_retail_router, prefix="/whaleRetailDelta", tags=["Longs & Shorts"])
router.include_router(anchored_whale_retail_router, prefix="/anchoredWhaleRetailDelta", tags=["Longs & Shorts"])
router.include_router(true_retail_long_short_router, prefix="/trueRetailLongShort", tags=["Longs & Shorts"])
router.include_router(whale_position_dominance_router, prefix="/whalePositionDominance", tags=["Longs & Shorts"])
router.include_router(trader_sentiment_gap_router, prefix="/traderSentimentGap", tags=["Longs & Shorts"])


router.include_router(global_liquidation_router, prefix="/liquidation", tags=["Liquidity"])
router.include_router(anchored_liq_levels_count_delta_router, prefix="/anchoredLiqLevelsCount", tags=["Liquidity"])
router.include_router(anchored_liq_levels_size_delta_router, prefix="/anchoredLiqLevelsSize", tags=["Liquidity"])
router.include_router(liquidation_levels_tv, prefix="/liquidationLevelsTV", tags=["Liquidity"])
router.include_router(average_leverage_used_router, prefix="/averageLeverageUsed", tags=["Liquidity"])
router.include_router(average_leverage_delta_router, prefix="/averageLeverageDelta", tags=["Liquidity"])
router.include_router(liquidation_heatmap_router, prefix="/liquidationHeatmap", tags=["Liquidity"])
router.include_router(liquidation_levels_router, prefix="/liquidationLevels", tags=["Liquidity"])
router.include_router(cumulative_liq_level_router, prefix="/cumulativeLiqLevel", tags=["Liquidity"])

router.include_router(profiles_tool_router, prefix="/profilesTool", tags=["Profile Tool"])
router.include_router(position_heatmap_router, prefix="/positionHeatmap", tags=["Position Heatmap"])

router.include_router(catalog_router, prefix="/catalog", tags=["Catalog"])


@router.get("/ping", summary="Health Check", operation_id="ping_health_check", tags=["System"])
async def ping():
    return "success"


router.include_router(data_availability, prefix="/dataAvailability", tags=["System"])
