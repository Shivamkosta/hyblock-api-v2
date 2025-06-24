import pytest

OK = 200


@pytest.mark.parametrize(
    "endpoint, expected_data",
    [
        (
            "/v2/topTraderAccounts?exchange=binancestable&coin=btC&timeframe=5m&limit=5&startTime=1750329900",
            [
                {"openDate": 1750329900, "longPct": 52.339999999999996, "shortPct": 47.660000000000004, "lsRatio": 1.0982},
                {"openDate": 1750330200, "longPct": 52.31, "shortPct": 47.69, "lsRatio": 1.0969},
                {"openDate": 1750330500, "longPct": 52.300000000000004, "shortPct": 47.699999999999996, "lsRatio": 1.0964},
                {"openDate": 1750330800, "longPct": 52.300000000000004, "shortPct": 47.699999999999996, "lsRatio": 1.0964},
                {"openDate": 1750331100, "longPct": 52.28, "shortPct": 47.72, "lsRatio": 1.0956},
            ],
        ),
        (
            "v2/anchoredTopTraderAccounts?exchange=binanceCOINMARGIN&coin=btC&timeframe=15m&limit=5&anchor=1d&startTime=1750677300",
            [
                {"openDate": 1750677300, "cumulativeLongPct": 0.15000000000000568, "cumulativeShortPct": -0.14999999999999858},
                {"openDate": 1750678200, "cumulativeLongPct": 0.07000000000000739, "cumulativeShortPct": -0.07000000000000028},
                {"openDate": 1750679100, "cumulativeLongPct": 0.05000000000001137, "cumulativeShortPct": -0.04999999999999716},
                {"openDate": 1750680000, "cumulativeLongPct": 0.07000000000000739, "cumulativeShortPct": -0.07000000000000028},
                {"openDate": 1750680900, "cumulativeLongPct": 0.04000000000000625, "cumulativeShortPct": -0.03999999999999915},
            ],
        ),
        (
            "v2/anchoredTopTraderPositions?exchange=binancestable&coin=btC&timeframe=1h&limit=5&anchor=4h&startTime=1750662000",
            [
                {"openDate": 1750662000, "cumulativeLongPct": -1.009999999999998, "cumulativeShortPct": 1.009999999999998},
                {"openDate": 1750665600, "cumulativeLongPct": 0.0, "cumulativeShortPct": 0.0},
                {"openDate": 1750669200, "cumulativeLongPct": 0.4799999999999969, "cumulativeShortPct": -0.4799999999999969},
                {"openDate": 1750672800, "cumulativeLongPct": 0.5700000000000003, "cumulativeShortPct": -0.5699999999999932},
                {"openDate": 1750676400, "cumulativeLongPct": 0.7899999999999991, "cumulativeShortPct": -0.789999999999992},
            ],
        ),
        (
            "v2/topTraderPositions?exchange=binancestable&coin=btC&timeframe=4h&limit=5&startTime=1750608000",
            [
                {"openDate": 1750608000, "longPct": 60.519999999999996, "shortPct": 39.48, "lsRatio": 1.5332},
                {"openDate": 1750622400, "longPct": 60.01, "shortPct": 39.989999999999995, "lsRatio": 1.5005},
                {"openDate": 1750636800, "longPct": 60.17, "shortPct": 39.83, "lsRatio": 1.511},
                {"openDate": 1750651200, "longPct": 59.29, "shortPct": 40.71, "lsRatio": 1.4561},
                {"openDate": 1750665600, "longPct": 60.050000000000004, "shortPct": 39.95, "lsRatio": 1.5028},
            ],
        ),
    ],
    ids=["validate_topTraderAccounts", "validate_anchoredTopTraderAccounts", "validate_anchoredTopTraderPositions", "validate_topTraderPositions"],
)
def test_top_traders(client, headers, endpoint, expected_data):
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
