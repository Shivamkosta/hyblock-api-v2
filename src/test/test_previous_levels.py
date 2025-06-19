OK = 200


def test_previous_levels(client, headers):
    endpoint = "/v2/pdLevels?coin=btc&timeframe=15m&limit=500&exchange=binancestable&startTime=1749945600"
    expected_data = [
        {"openDate": 1749945600, "pdOpen": 105359.9, "pdHigh": 106099.4, "pdLow": 104399.9, "pdEq": 105249.65},
        {"openDate": 1750032000, "pdOpen": 105534.6, "pdHigh": 108900.0, "pdLow": 104920.0, "pdEq": 106910.0},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    for idx, item in enumerate(expected_data):
        assert item == data[idx]
