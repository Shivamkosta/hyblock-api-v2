OK = 200


def test_leaderboard(client, headers):
    endpoint = "/v2/leaderboardNotionalProfit?timeframe=5m&limit=500&user=all&startTime=1750118400"
    expected_data = [{"openDate": 1750118400, "total": 5503122214923.0}, {"openDate": 1750204800, "total": 5503126261523.0}]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
