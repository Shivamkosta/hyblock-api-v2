import pytest

OK = 200


@pytest.mark.parametrize(
    "endpoint, expected_data",
    [
        (
            "/v2/leaderboardNotionalProfit?timeframe=5m&limit=500&user=all&startTime=1750118400",
            [{"openDate": 1750118400, "total": 5503122214923.0}, {"openDate": 1750204800, "total": 5503126261523.0}],
        ),
        (
            "/v2/leaderboardROEProfit?coin=btc&timeframe=1h&limit=50&exchange=bitmex&user=all&startTime=1750636800",
            [{"openDate":1750636800,"total":229522.01778355878},{"openDate":1750723200,"total":237492.70085046225},{"openDate":1750809600,"total":237574.2403341874}],
        ),
    ],
    ids=["validate_leaderboardNotionalProfit", "validate_leaderboardROEProfit"],
)

def test_leaderboard(client, headers, endpoint, expected_data):
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
