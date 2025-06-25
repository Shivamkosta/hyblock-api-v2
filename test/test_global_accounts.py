import pytest

OK = 200


@pytest.mark.parametrize(
    "endpoint, expected_data",
    [
        (
            "/v2/globalAccounts?exchange=binancestable&coin=btc&timeframe=5m&limit=5&startTime=1750249800",
            [
                {"openDate": 1750249800, "longPct": 50.73, "shortPct": 49.27, "lsRatio": 1.0296},
                {"openDate": 1750250100, "longPct": 50.64999999999999, "shortPct": 49.35, "lsRatio": 1.0263},
                {"openDate": 1750250400, "longPct": 50.470000000000006, "shortPct": 49.53, "lsRatio": 1.019},
                {"openDate": 1750250700, "longPct": 50.46000000000001, "shortPct": 49.54, "lsRatio": 1.0186},
                {"openDate": 1750251000, "longPct": 50.43, "shortPct": 49.57, "lsRatio": 1.0173},
            ],
        ),
        (
            "/v2/anchoredGlobalAccounts?exchange=binancestable&coin=btc&timeframe=15m&limit=5&anchor=1h&startTime=1750829400",
            [{"openDate":1750829400,"cumulativeLongPct":0.020000000000003126,"cumulativeShortPct":-0.020000000000003126},{"openDate":1750830300,"cumulativeLongPct":0.14999999999999858,"cumulativeShortPct":-0.15000000000000568},{"openDate":1750831200,"cumulativeLongPct":0.0,"cumulativeShortPct":0.0},{"openDate":1750832100,"cumulativeLongPct":0.010000000000005116,"cumulativeShortPct":-0.010000000000005116},{"openDate":1750833000,"cumulativeLongPct":0.0,"cumulativeShortPct":0.0}],
        ),
    ],
    ids=["validate_globalAccounts", "validate_anchoredGlobalAccounts"],
)
def test_global_accounts(client, headers, endpoint, expected_data):
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
