from datetime import datetime

import pytest

from src.app.core.utilities.data_helper import (
    accumulate_anchor,
    aggregate_exchange_nested_data,
    aggregate_non_nested_data,
    get_one_hour_collection_name,
    get_symbol,
    is_numeric,
    normalize_response,
)

sample_anchor_data = [
    {"openDate": 1750032000, "buyVolume": 33191075.567200005, "sellVolume": 55945938.776099995},
    {"openDate": 1750032900, "buyVolume": 85098071.15670007, "sellVolume": 72124431.2082},
    {"openDate": 1750033800, "buyVolume": 45008162.46220001, "sellVolume": 52685024.7137},
    {"openDate": 1750034700, "buyVolume": 26198356.952500004, "sellVolume": 39893702.34929999},
    {"openDate": 1750035600, "buyVolume": 54380469.365700014, "sellVolume": 94591714.56340002},
    {"openDate": 1750036500, "buyVolume": 42846074.95119999, "sellVolume": 45274570.8627},
    {"openDate": 1750037400, "buyVolume": 133594431.44709995, "sellVolume": 70597318.51790002},
    {"openDate": 1750038300, "buyVolume": 156965850.00699997, "sellVolume": 134267588.32730004},
    {"openDate": 1750039200, "buyVolume": 96523726.22129998, "sellVolume": 86543375.425},
    {"openDate": 1750040100, "buyVolume": 58836146.1271, "sellVolume": 85345772.44439998},
    {"openDate": 1750041000, "buyVolume": 38840977.59250001, "sellVolume": 47537192.62360001},
    {"openDate": 1750041900, "buyVolume": 24993482.190899994, "sellVolume": 24227319.4119},
    {"openDate": 1750042800, "buyVolume": 52734247.814000025, "sellVolume": 33870067.920700006},
    {"openDate": 1750043700, "buyVolume": 34740183.280099995, "sellVolume": 28608657.136499997},
    {"openDate": 1750044600, "buyVolume": 18501912.644899998, "sellVolume": 23104721.621900003},
    {"openDate": 1750045500, "buyVolume": 50946880.6756, "sellVolume": 30035306.768799998},
    {"openDate": 1750046400, "buyVolume": 90531413.2835, "sellVolume": 41022007.6241},
    {"openDate": 1750047300, "buyVolume": 261352895.43599984, "sellVolume": 156428331.5461},
    {"openDate": 1750048200, "buyVolume": 56817048.3549, "sellVolume": 67769939.5645},
    {"openDate": 1750049100, "buyVolume": 57224966.957300015, "sellVolume": 47545426.69459998},
    {"openDate": 1750050000, "buyVolume": 93485708.59240001, "sellVolume": 86078069.445},
    {"openDate": 1750050900, "buyVolume": 184534621.6579001, "sellVolume": 96888219.11840001},
    {"openDate": 1750051800, "buyVolume": 139061718.5922001, "sellVolume": 145711675.06030005},
    {"openDate": 1750052700, "buyVolume": 48585029.3517, "sellVolume": 65832434.573800005},
    {"openDate": 1750053600, "buyVolume": 54441938.4714, "sellVolume": 51705874.178100005},
    {"openDate": 1750054500, "buyVolume": 55232531.78940001, "sellVolume": 40812946.94729999},
    {"openDate": 1750055400, "buyVolume": 56696037.916, "sellVolume": 60168789.78849999},
    {"openDate": 1750056300, "buyVolume": 34151553.13770001, "sellVolume": 52866750.66200001},
    {"openDate": 1750057200, "buyVolume": 59426080.74850001, "sellVolume": 48453639.812300004},
    {"openDate": 1750058100, "buyVolume": 117344551.1335999, "sellVolume": 44057185.548400015},
    {"openDate": 1750059000, "buyVolume": 485704192.1480998, "sellVolume": 260718621.92130014},
    {"openDate": 1750059900, "buyVolume": 57453381.02280002, "sellVolume": 90689189.5206},
    {"openDate": 1750060800, "buyVolume": 51673137.61939998, "sellVolume": 54499374.25259999},
    {"openDate": 1750061700, "buyVolume": 32863663.632800005, "sellVolume": 77418155.07030001},
    {"openDate": 1750062600, "buyVolume": 64386431.20500003, "sellVolume": 51754816.1225},
    {"openDate": 1750063500, "buyVolume": 65845158.94679999, "sellVolume": 52044511.88119999},
    {"openDate": 1750064400, "buyVolume": 40443060.799199976, "sellVolume": 72516929.11039999},
    {"openDate": 1750065300, "buyVolume": 33200501.045100003, "sellVolume": 52912914.08019997},
    {"openDate": 1750066200, "buyVolume": 39339691.938200004, "sellVolume": 42620630.92720001},
]
expected_anchor_response = [
    {"openDate": 1750032000, "cumulativeDelta": -22754863.20889999},
    {"openDate": 1750032900, "cumulativeDelta": -9781223.260399908},
    {"openDate": 1750033800, "cumulativeDelta": -17458085.511899896},
    {"openDate": 1750034700, "cumulativeDelta": -31153430.90869988},
    {"openDate": 1750035600, "cumulativeDelta": -71364676.10639988},
    {"openDate": 1750036500, "cumulativeDelta": -73793172.01789989},
    {"openDate": 1750037400, "cumulativeDelta": -10796059.088699952},
    {"openDate": 1750038300, "cumulativeDelta": 11902202.590999976},
    {"openDate": 1750039200, "cumulativeDelta": 21882553.387299955},
    {"openDate": 1750040100, "cumulativeDelta": -4627072.9300000295},
    {"openDate": 1750041000, "cumulativeDelta": -13323287.961100034},
    {"openDate": 1750041900, "cumulativeDelta": -12557125.182100039},
    {"openDate": 1750042800, "cumulativeDelta": 6307054.71119998},
    {"openDate": 1750043700, "cumulativeDelta": 12438580.854799978},
    {"openDate": 1750044600, "cumulativeDelta": 7835771.877799973},
    {"openDate": 1750045500, "cumulativeDelta": 28747345.784599975},
    {"openDate": 1750046400, "cumulativeDelta": 78256751.44399998},
    {"openDate": 1750047300, "cumulativeDelta": 183181315.33389983},
    {"openDate": 1750048200, "cumulativeDelta": 172228424.12429982},
    {"openDate": 1750049100, "cumulativeDelta": 181907964.38699985},
    {"openDate": 1750050000, "cumulativeDelta": 189315603.53439987},
    {"openDate": 1750050900, "cumulativeDelta": 276962006.0739},
    {"openDate": 1750051800, "cumulativeDelta": 270312049.60580003},
    {"openDate": 1750052700, "cumulativeDelta": 253064644.3837},
    {"openDate": 1750053600, "cumulativeDelta": 255800708.67700002},
    {"openDate": 1750054500, "cumulativeDelta": 270220293.51910007},
    {"openDate": 1750055400, "cumulativeDelta": 266747541.64660007},
    {"openDate": 1750056300, "cumulativeDelta": 248032344.12230006},
    {"openDate": 1750057200, "cumulativeDelta": 259004785.05850005},
    {"openDate": 1750058100, "cumulativeDelta": 332292150.64369994},
    {"openDate": 1750059000, "cumulativeDelta": 557277720.8704996},
    {"openDate": 1750059900, "cumulativeDelta": 524041912.3726996},
    {"openDate": 1750060800, "cumulativeDelta": 521215675.7394996},
    {"openDate": 1750061700, "cumulativeDelta": 476661184.3019996},
    {"openDate": 1750062600, "cumulativeDelta": 489292799.38449967},
    {"openDate": 1750063500, "cumulativeDelta": 503093446.45009965},
    {"openDate": 1750064400, "cumulativeDelta": 471019578.1388996},
    {"openDate": 1750065300, "cumulativeDelta": 451307165.10379964},
    {"openDate": 1750066200, "cumulativeDelta": 448026226.1147996},
]


def test_anchor_function():
    def compute_delta_fn(entry, _):
        delta = entry.get("buyVolume", 0) - entry.get("sellVolume", 0)
        return {"cumulativeDelta": delta}

    try:
        result = accumulate_anchor(
            data=sample_anchor_data,
            anchor_period="1d",
            compute_delta_fn=compute_delta_fn,
            output_keys=["cumulativeDelta"],
            init_values=["buyVolume", "sellVolume"],
            remove_keys=["buyVolume", "sellVolume"],
            align_to_period=True,
        )
        assert result == expected_anchor_response
    except Exception:
        assert False


def test_is_numeric():
    assert is_numeric(2) == True, "Test if int 2 is numeric"
    assert is_numeric("2") == True, "Test if string '2' is numeric"
    assert is_numeric(2.3) == True, "Test if float 2.3 is numeric"
    assert is_numeric("str_value") == False, "Test if string 'str_value' is numeric"


def test_get_symbol():
    assert get_symbol("binance", "btc") == "btcusdt", "Testing for binance"
    assert get_symbol("bybit", "btc") == "btcusd", "Testing for bybit"
    assert get_symbol("bitmex", "btc") == "xbtusd", "Testing for bitmex"
    assert get_symbol("bitfinex", "btc") == "tbtcusd", "Testing for bitfinex"
    assert get_symbol("phemex", "btc") == "btcusdt", "Testing for phemex"
    assert get_symbol("binancespot", "btc") == "btcusdt", "Testing for binancespot"
    assert get_symbol("arkham", "btc") == "btcusdt", "Testing for arkham"
    assert get_symbol("arkhamspot", "btc") == "btcusdt", "Testing for arkhamspot"
    assert get_symbol("coinbase", "btc") == "btcusd", "Testing for coinbase"
    assert get_symbol("gemini", "btc") == "btcusd", "Testing for gemini"
    assert get_symbol("deribit", "btc") == "btcusd", "Testing for deribit"
    assert get_symbol("okx", "btc") == "btcusd", "Testing for okx"
    assert get_symbol("huobi", "btc") == "btcusd", "Testing for huobi"
    assert get_symbol("binancecoinmargin", "btc") == "btcusd", "Testing for binancecoinmargin"
    assert get_symbol("huobi", "btc", True) == "btcusdt", "Testing for huobi liquidation"


sample_aggregate_non_nested_data = [
    [
        {"totalBotTrade": 254, "buy": 95, "sell": 159, "delta": -64, "openDate": 1750064400},
        {"totalBotTrade": 164, "buy": 38, "sell": 126, "delta": -88, "openDate": 1750065300},
        {"totalBotTrade": 107, "buy": 24, "sell": 83, "delta": -59, "openDate": 1750066200},
        {"totalBotTrade": 140, "buy": 40, "sell": 100, "delta": -60, "openDate": 1750067100},
        {"totalBotTrade": 189, "buy": 87, "sell": 102, "delta": -15, "openDate": 1750068000},
    ],
    [
        {"totalBotTrade": 1, "buy": 1, "sell": 0, "delta": 1, "openDate": 1750064400},
        {"totalBotTrade": 0, "buy": 0, "sell": 0, "delta": 0, "openDate": 1750065300},
        {"totalBotTrade": 0, "buy": 0, "sell": 0, "delta": 0, "openDate": 1750066200},
        {"totalBotTrade": 1, "buy": 0, "sell": 1, "delta": -1, "openDate": 1750067100},
        {"totalBotTrade": 1, "buy": 1, "sell": 0, "delta": 1, "openDate": 1750068000},
    ],
    [
        {"totalBotTrade": 0, "buy": 0, "sell": 0, "delta": 0, "openDate": 1750064400},
        {"totalBotTrade": 0, "buy": 0, "sell": 0, "delta": 0, "openDate": 1750065300},
        {"totalBotTrade": 0, "buy": 0, "sell": 0, "delta": 0, "openDate": 1750066200},
        {"totalBotTrade": 0, "buy": 0, "sell": 0, "delta": 0, "openDate": 1750067100},
        {"totalBotTrade": 0, "buy": 0, "sell": 0, "delta": 0, "openDate": 1750068000},
    ],
    [],
]
expected_aggregate_non_nested_data = [
    {"openDate": 1750064400, "totalBotTrade": 255, "buy": 96, "sell": 159, "delta": -63},
    {"openDate": 1750065300, "totalBotTrade": 164, "buy": 38, "sell": 126, "delta": -88},
    {"openDate": 1750066200, "totalBotTrade": 107, "buy": 24, "sell": 83, "delta": -59},
    {"openDate": 1750067100, "totalBotTrade": 141, "buy": 40, "sell": 101, "delta": -61},
    {"openDate": 1750068000, "totalBotTrade": 190, "buy": 88, "sell": 102, "delta": -14},
]


def test_aggregate_non_nested_data():
    try:
        result = aggregate_non_nested_data(sample_aggregate_non_nested_data, ["totalBotTrade", "buy", "sell", "delta"], {"startTime": 1750064400, "endTime": 1750068900, "interval": 900})
        assert result == expected_aggregate_non_nested_data
    except Exception:
        assert False


sample_aggregate_nested_data = [
    [
        {"0To100": {"buyVolume": 0, "sellVolume": 0}, "100To1k": {"buyVolume": 297537.10899999994, "sellVolume": 363501.51420000015}, "openDate": 1750068300},
        {"0To100": {"buyVolume": 0, "sellVolume": 0}, "100To1k": {"buyVolume": 143826.97539999997, "sellVolume": 141792.59300000002}, "openDate": 1750068600},
        {"0To100": {"buyVolume": 0, "sellVolume": 0}, "100To1k": {"buyVolume": 134213.28999999995, "sellVolume": 168914.80640000003}, "openDate": 1750068900},
        {"0To100": {"buyVolume": 0, "sellVolume": 0}, "100To1k": {"buyVolume": 102896.9948, "sellVolume": 187270.31000000006}, "openDate": 1750069200},
    ],
    [
        {"0To100": {"buyVolume": 0, "sellVolume": 0}, "100To1k": {"buyVolume": 9300, "sellVolume": 6100}, "openDate": 1750068300},
        {"0To100": {"buyVolume": 0, "sellVolume": 0}, "100To1k": {"buyVolume": 2300, "sellVolume": 1800}, "openDate": 1750068600},
        {"0To100": {"buyVolume": 0, "sellVolume": 0}, "100To1k": {"buyVolume": 600, "sellVolume": 2100}, "openDate": 1750068900},
        {"0To100": {"buyVolume": 0, "sellVolume": 0}, "100To1k": {"buyVolume": 1000, "sellVolume": 300}, "openDate": 1750069200},
    ],
    [
        {"0To100": {"buyVolume": 1080.0, "sellVolume": 921.0}, "100To1k": {"buyVolume": 20238.0, "sellVolume": 15518.0}, "openDate": 1750068300},
        {"0To100": {"buyVolume": 273.0, "sellVolume": 32.0}, "100To1k": {"buyVolume": 11302.0, "sellVolume": 6130.0}, "openDate": 1750068600},
        {"0To100": {"buyVolume": 410.0, "sellVolume": 122.0}, "100To1k": {"buyVolume": 2763.0, "sellVolume": 4742.0}, "openDate": 1750068900},
        {"0To100": {"buyVolume": 135.0, "sellVolume": 133.0}, "100To1k": {"buyVolume": 2944.0, "sellVolume": 3911.0}, "openDate": 1750069200},
    ],
    [],
]
expected_aggregate_nested_data = [
    {"openDate": 1750068300, "buyVolume": 328155.10899999994},
    {"openDate": 1750068600, "buyVolume": 157701.97539999997},
    {"openDate": 1750068900, "buyVolume": 137986.28999999995},
    {"openDate": 1750069200, "buyVolume": 106975.9948},
]


def test_aggregate_nested_data():
    try:
        result = aggregate_exchange_nested_data(
            sample_aggregate_nested_data, ["0To100", "100To1k"], {"startTime": 1750068300, "endTime": 1750069800, "interval": 300, "aggregation_fields": ["buyVolume"]}
        )
        assert result == expected_aggregate_nested_data
    except Exception:
        assert False


@pytest.mark.parametrize(
    "coll_name, expected",
    [
        ("binance_oi", (60, "binance_oi")),  # Valid collection, no suffix
        ("trade", (3600, "trade_1h")),  # Invalid collection, adds _1h
        ("fear_greed", (60, "fear_greed")),  # Valid collection
        ("global_long_short", (60, "global_long_short")),  # Valid collection
        ("global_cvd", (3600, "global_cvd_1h")),  # Invalid collection
    ],
    ids=[
        "valid_binance_oi",
        "invalid_trade",
        "valid_fear_greed",
        "valid_global_long_short",
        "invalid_global_cvd",
    ],
)
def test_get_one_hour_collection_name(coll_name, expected):
    """Test get_one_hour_collection_name for various collection names."""
    result = get_one_hour_collection_name(coll_name)
    assert result == expected, f"Expected {expected} for {coll_name}, got {result}"


sample_normalize_response = [
    {"_id": datetime(2025, 6, 16, 10, 53), "fundingRate": -0.0014, "indicativeFundingRate": 0.01},
    {"_id": datetime(2025, 6, 16, 10, 54), "fundingRate": -0.0014, "indicativeFundingRate": 0.01},
    {"_id": datetime(2025, 6, 16, 10, 55), "fundingRate": -0.0014, "indicativeFundingRate": 0.01},
    {"_id": datetime(2025, 6, 16, 10, 56), "fundingRate": -0.0014, "indicativeFundingRate": 0.01},
    {"_id": datetime(2025, 6, 16, 10, 57), "fundingRate": -0.0014, "indicativeFundingRate": 0.01},
]
expected_normalize_response = [
    {"fundingRate": -0.0014, "indicativeFundingRate": 0.01, "openDate": 1750071180},
    {"fundingRate": -0.0014, "indicativeFundingRate": 0.01, "openDate": 1750071240},
    {"fundingRate": -0.0014, "indicativeFundingRate": 0.01, "openDate": 1750071300},
    {"fundingRate": -0.0014, "indicativeFundingRate": 0.01, "openDate": 1750071360},
    {"fundingRate": -0.0014, "indicativeFundingRate": 0.01, "openDate": 1750071420},
]


def test_normalize_response():
    result = normalize_response(sample_normalize_response)
    assert result == expected_normalize_response


sample_orderbook_pipeline_data = {}
