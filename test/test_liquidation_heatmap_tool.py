OK = 200


def test_liquidation_heatmap(client, headers):
    endpoint = "/v2/liquidationHeatmap?coin=btc&exchange=binancestable&leverage=l1,l2,l3,l4,l5&lookback=12H &timestamp=1750336200&ohlcgraph=binancestable&scaling=maX"
    expected_data = [
        {"timestamp": 1750336200, "size": 0.0, "startingPrice": 129500.0, "endingPrice": 129525.0, "side": "short"},
        {"timestamp": 1750336200, "size": 0.0, "startingPrice": 129475.0, "endingPrice": 129500.0, "side": "short"},
        {"timestamp": 1750336200, "size": 0.0, "startingPrice": 129450.0, "endingPrice": 129475.0, "side": "short"},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    for idx, item in enumerate(expected_data):
        assert item == data[idx]
