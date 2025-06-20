OK = 200


def test_liquidation_levels_tv(client, headers):
    endpoint = "/v2/liquidationLevelsTV?exchange=binancestable&coin=btc&openDuration=70&tier=1&oidv=-1,1&timestamp=1750319340&leverage=high&position=long"
    expected_data = [
        {"timestamp": 1750319340, "creationDate": 1745195220, "tier": 1, "price": 85443.2, "leverage": "high", "side": "long", "openDuration": 85402},
        {"timestamp": 1750319340, "creationDate": 1745195280, "tier": 1, "price": 85703.3, "leverage": "high", "side": "long", "openDuration": 85401},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    for idx, item in enumerate(expected_data):
        assert item == data[idx]
