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
    ],
    ids=["validate_netLongShort", "validate_netLongShortDelta"],
)

def test_global_net_long_short(client, headers, endpoint, expected_data):
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
