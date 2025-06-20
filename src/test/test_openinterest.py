OK = 200


def test_openinterest(client, headers):
    endpoint = "/v2/openInterest?exchange=binancestable&coin=btc&timeframe=5m&startTime=1750318500&limit=5"
    expected_data = [
        {"openDate": 1750318500, "open": 8068493793.870999, "low": 8067996272.38, "high": 8072190728.297999, "close": 8071568039.345799},
        {"openDate": 1750318800, "open": 8071568039.345799, "low": 8067857721.5838, "high": 8072292579.1008, "close": 8067857721.5838},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK, response.json()
    data = response.json()["data"]
    for idx, item in enumerate(expected_data):
        assert item == data[idx]
