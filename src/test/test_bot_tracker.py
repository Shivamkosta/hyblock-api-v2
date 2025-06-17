OK = 200


def test_bot_tracker(client, headers):
    endpoint = "/v2/botTracker?exchange=binancestable&coin=btC&timeframe=5m&limit=5&startTime=1750077300&marketTypes=all"
    expected_data = [
        {"openDate": 1750077300, "totalBotTrade": 40, "buy": 28, "sell": 12, "delta": 16, "total": 40},
        {"openDate": 1750077600, "totalBotTrade": 52, "buy": 32, "sell": 20, "delta": 12, "total": 52},
        {"openDate": 1750077900, "totalBotTrade": 44, "buy": 29, "sell": 15, "delta": 14, "total": 44},
        {"openDate": 1750078200, "totalBotTrade": 32, "buy": 17, "sell": 15, "delta": 2, "total": 32},
        {"openDate": 1750078500, "totalBotTrade": 37, "buy": 8, "sell": 29, "delta": -21, "total": 37},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]

    for resp, exp in zip(data, expected_data):
        assert resp["openDate"] == exp["openDate"]
        for key in ["total", "buy", "sell", "delta"]:
            assert int(resp[key]) == exp[key], f"{key} mismatch"
