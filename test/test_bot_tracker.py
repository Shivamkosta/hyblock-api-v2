OK = 200


def test_bot_tracker(client, headers):
    endpoint = "/v2/botTracker?exchange=binancestable&coin=btC&timeframe=5m&limit=5&startTime=1750077300&marketTypes=all"
    expected_data = [
        {"openDate": 1750077300, "buy": 28.0, "sell": 12.0, "delta": 16.0, "total": 40.0},
        {"openDate": 1750077600, "buy": 32.0, "sell": 20.0, "delta": 12.0, "total": 52.0},
        {"openDate": 1750077900, "buy": 29.0, "sell": 15.0, "delta": 14.0, "total": 44.0},
        {"openDate": 1750078200, "buy": 17.0, "sell": 15.0, "delta": 2.0, "total": 32.0},
        {"openDate": 1750078500, "buy": 8.0, "sell": 29.0, "delta": -21.0, "total": 37.0},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
