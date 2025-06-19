OK = 200


def test_global_net_long_short(client, headers):
    endpoint = "/v2/netLongShort?exchange=binancestable&coin=btc&timeframe=5m&limit=5&startTime=1750251000"
    expected_data = [
        {"openDate": 1750251000, "netLongs": 9028504.478004307, "netShorts": -1470341.5186041298},
        {"openDate": 1750251300, "netLongs": -3365835.629543174, "netShorts": 344040.88034235174},
        {"openDate": 1750251600, "netLongs": -18489546.580382753, "netShorts": -3643576.304317067},
        {"openDate": 1750251900, "netLongs": 470855.30494224816, "netShorts": 6069261.298357846},
        {"openDate": 1750252200, "netLongs": -4818395.818597132, "netShorts": 2374790.0869973255},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
