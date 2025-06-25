import pytest

OK = 200


@pytest.mark.parametrize(
    "endpoint, expected_data",
    [
        (
            "/v2/netLongShort?exchange=binancestable&coin=btc&timeframe=5m&limit=5&startTime=1750251000",
            [
                {"openDate": 1750251000, "netLongs": 9028504.478004307, "netShorts": -1470341.5186041298},
                {"openDate": 1750251300, "netLongs": -3365835.629543174, "netShorts": 344040.88034235174},
                {"openDate": 1750251600, "netLongs": -18489546.580382753, "netShorts": -3643576.304317067},
                {"openDate": 1750251900, "netLongs": 470855.30494224816, "netShorts": 6069261.298357846},
                {"openDate": 1750252200, "netLongs": -4818395.818597132, "netShorts": 2374790.0869973255},
            ],
        ),
        (
            "v2/netLongShortDelta?exchange=bybitcoinmargin&coin=btc&timeframe=5m&limit=5&startTime=1750684500",
            [{"openDate":1750684500,"netLongShortDelta":-138934.1495658821},{"openDate":1750684800,"netLongShortDelta":-355404.2573802395},{"openDate":1750685100,"netLongShortDelta":-487415.07715843385},{"openDate":1750685400,"netLongShortDelta":-25728.921166701766},{"openDate":1750685700,"netLongShortDelta":2195343.118138752}],
        ),
(
            "/v2/anchoredCLS?exchange=binancestable&coin=btc&timeframe=15m&limit=5&anchor=1d&startTime=1750851000",
            [{"openDate":1750851000,"cumulativeNetLongs":151504047.37071615,"cumulativeNetShorts":92074842.5128831},{"openDate":1750851900,"cumulativeNetLongs":148968420.78776374,"cumulativeNetShorts":90185927.50183658},{"openDate":1750852800,"cumulativeNetLongs":132792878.52262804,"cumulativeNetShorts":91224891.5477712},{"openDate":1750853700,"cumulativeNetLongs":134034047.44582367,"cumulativeNetShorts":98008694.18897624},{"openDate":1750854600,"cumulativeNetLongs":142942506.4692862,"cumulativeNetShorts":102358638.69771452}],
        ),
(
            "/v2/anchoredCLSD?exchange=bybitcoinmargin&coin=btc&timeframe=5m&limit=5&anchor=1h&startTime=1750854600",
            [{"openDate":1750854600,"cumulativeLongShortDelta":-2059606.5624170012},{"openDate":1750854900,"cumulativeLongShortDelta":-1716644.7036088738},{"openDate":1750855200,"cumulativeLongShortDelta":-1908131.8306667986},{"openDate":1750855500,"cumulativeLongShortDelta":-1884023.8875988054},{"openDate":1750855800,"cumulativeLongShortDelta":-1854268.5581753028}],
        ),
    ],
    ids=["validate_netLongShort", "validate_netLongShortDelta", "validate_anchoredCLS", "validate_anchoredCLSD"],
)

def test_global_net_long_short(client, headers, endpoint, expected_data):
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
