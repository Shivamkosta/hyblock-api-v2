OK = 200


def test_slippage(client, headers):
    endpoint = "/v2/slippage?coin=btc&timeframe=1m&limit=5&exchange=binancestable,bitmex,bybitcoinmargin,bitfinex&tradeType=all&marketTypes=all&startTime=1750320600"
    expected_data = [
        {"openDate": 1750320600, "max": 20.0, "averageMax": 11.82499999999709, "total": 197.29999999998836},
        {"openDate": 1750320660, "max": 9.599999999991269, "averageMax": 5.899999999997817, "total": 82.40000000000873},
        {"openDate": 1750320720, "max": 6.80000000000291, "averageMax": 3.750000000003638, "total": 57.70000000002619},
        {"openDate": 1750320780, "max": 3.2000000000116415, "averageMax": 1.1000000000021828, "total": 12.700000000026193},
        {"openDate": 1750320840, "max": 5.100000000005821, "averageMax": 1.7249999999985448, "total": 25.499999999985448},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
