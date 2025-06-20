OK = 200


def test_previous_levels(client, headers):
    endpoint = "/v2/pdLevels?coin=btc&timeframe=1d&limit=5&exchange=binancestable&startTime=1707177600"
    expected_data = [
        {"openDate": 1707177600, "pdOpen": 42570.3, "pdHigh": 43580.0, "pdLow": 42235.1, "pdEq": 42907.55},
        {"openDate": 1707264000, "pdOpen": 42692.9, "pdHigh": 43378.8, "pdLow": 42559.8, "pdEq": 42969.3},
        {"openDate": 1707350400, "pdOpen": 43079.1, "pdHigh": 44388.0, "pdLow": 42763.4, "pdEq": 43575.7},
        {"openDate": 1707436800, "pdOpen": 44326.2, "pdHigh": 45600.0, "pdLow": 44306.8, "pdEq": 44953.4},
        {"openDate": 1707523200, "pdOpen": 45269.1, "pdHigh": 48230.3, "pdLow": 45218.1, "pdEq": 46724.2},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    for idx, item in enumerate(expected_data):
        assert item == data[idx]
