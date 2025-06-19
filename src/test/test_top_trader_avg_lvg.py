OK = 200


def test_top_trader_avg_lvg(client, headers):
    endpoint = "/v2/averageLeverageUsed?coin=btc&timeframe=5m&limit=5&anchor=1h&exchange=okx&startTime=1750329900"
    expected_data = [
        {"openDate": 1750329900, "avgLongLev": 11.389521640091116, "avgShortLev": 11.49425287356322},
        {"openDate": 1750330200, "avgLongLev": 11.337868480725623, "avgShortLev": 11.560693641618498},
        {"openDate": 1750330500, "avgLongLev": 11.389521640091116, "avgShortLev": 11.49425287356322},
        {"openDate": 1750330800, "avgLongLev": 11.350737797956867, "avgShortLev": 11.547344110854503},
        {"openDate": 1750331100, "avgLongLev": 11.350737797956867, "avgShortLev": 11.547344110854503},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
