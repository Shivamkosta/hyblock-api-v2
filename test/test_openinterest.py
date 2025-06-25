import pytest

OK = 200


@pytest.mark.parametrize(
    "endpoint, expected_data",
    [
        (
            "/v2/openInterest?exchange=binancestable&coin=btc&timeframe=5m&startTime=1750318500&limit=5",
            [
                {"openDate": 1750318500, "open": 8068493793.870999, "low": 8067996272.38, "high": 8072190728.297999, "close": 8071568039.345799},
                {"openDate": 1750318800, "open": 8071568039.345799, "low": 8067857721.5838, "high": 8072292579.1008, "close": 8067857721.5838},
            ],
        ),
        (
            "/v2/openInterestDelta?exchange=binancestable,bybitcoinmargin&coin=btc&timeframe=15m&limit=5&startTime=1750672800",
            [
                {"openDate": 1750672800, "openInterestDelta": -2533729.0352020264},
                {"openDate": 1750673700, "openInterestDelta": -5031243.221698761},
                {"openDate": 1750674600, "openInterestDelta": -18063876.15919876},
                {"openDate": 1750675500, "openInterestDelta": 25149325.11689949},
                {"openDate": 1750676400, "openInterestDelta": -15757158.594600677},
            ],
        ),
        (
            "/v2/anchoredOIDelta?exchange=binancestable,bitmex&coin=btc&timeframe=1h&limit=5&startTime=1750658400&anchor=4h",
            [
                {"openDate": 1750658400, "cumulativeOIDelta": 32131680.388400078},
                {"openDate": 1750662000, "cumulativeOIDelta": 36176432.31360054},
                {"openDate": 1750665600, "cumulativeOIDelta": 38729407.29540062},
                {"openDate": 1750669200, "cumulativeOIDelta": -3273966.9111995697},
                {"openDate": 1750672800, "cumulativeOIDelta": 2145807.789601326},
            ],
        ),
    ],
    ids=["validate_openInterest", "validate_openInterestDelta", "anchoredOIDelta"],
)
def test_openinterest(client, headers, endpoint, expected_data):
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK, response.json()
    data = response.json()["data"]
    for idx, item in enumerate(expected_data):
        assert item == data[idx]
