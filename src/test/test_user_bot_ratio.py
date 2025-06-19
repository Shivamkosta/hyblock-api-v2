OK = 200


def test_user_bot(client, headers):
    endpoint = "/v2/userBotRatio?exchange=bitmex&coin=btc&timeframe=15m&limit=5&startTime=1750327200"
    expected_data = [
        {"openDate": 1750327200, "users": 1678.0, "bots": 23017.0, "ubRatio": 0.932051022474185},
        {"openDate": 1750328100, "users": 1630.0, "bots": 22952.0, "ubRatio": 0.9336913188511919},
        {"openDate": 1750329000, "users": 1698.0, "bots": 22968.0, "ubRatio": 0.9311603016297738},
        {"openDate": 1750329900, "users": 1677.0, "bots": 23019.0, "ubRatio": 0.9320942662779398},
        {"openDate": 1750330800, "users": 1705.0, "bots": 23164.0, "ubRatio": 0.9314407495275242},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
