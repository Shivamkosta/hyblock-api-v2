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
            "/v2/anchoredGlobalAccounts?exchange=binancecoinmargin&coin=btc&timeframe=5m&limit=5&anchor=1h&startTime=1750682700",
            [{"openDate":1750682700,"cumulativeLongPct":0.01999999999999602,"cumulativeShortPct":-0.01999999999999602},{"openDate":1750683000,"cumulativeLongPct":0.06999999999999318,"cumulativeShortPct":-0.07000000000000028},{"openDate":1750683300,"cumulativeLongPct":0.11999999999999034,"cumulativeShortPct":-0.11999999999999744},{"openDate":1750683600,"cumulativeLongPct":0.0,"cumulativeShortPct":0.0},{"openDate":1750683900,"cumulativeLongPct":-0.05999999999998806,"cumulativeShortPct":0.060000000000002274}],
        ),
    ],
    ids=["validate_globalAccounts", "validate_anchoredGlobalAccounts"],
)
def test_globalaccounts(client, headers, endpoint, expected_data):
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
