OK = 200


def test_liquidation_levels_tool(client, headers):
    endpoint = "/v2/liquidationLevels?coin=btC&exchange=binancestable&leverage=25&position=long&timestamp=1750318920"
    expected_data = [
        {"timestamp": 1750318920, "creationDate": 1749919800, "size": 40267711.14, "price": 100699.86, "leverage": "25", "side": "long", "openDuration": 6652},
        {"timestamp": 1750318920, "creationDate": 1749919860, "size": 37706723.96, "price": 100672.3, "leverage": "25", "side": "long", "openDuration": 6651},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    for idx, item in enumerate(expected_data):
        assert item == data[idx]
