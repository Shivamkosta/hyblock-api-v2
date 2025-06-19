OK = 200


def test_top_traders(client, headers):
    endpoint = "/v2/topTraderAccounts?exchange=binancestable&coin=btC&timeframe=5m&limit=5&startTime=1750329900"
    expected_data = [
        {"openDate": 1750329900, "longPct": 52.339999999999996, "shortPct": 47.660000000000004, "lsRatio": 1.0982},
        {"openDate": 1750330200, "longPct": 52.31, "shortPct": 47.69, "lsRatio": 1.0969},
        {"openDate": 1750330500, "longPct": 52.300000000000004, "shortPct": 47.699999999999996, "lsRatio": 1.0964},
        {"openDate": 1750330800, "longPct": 52.300000000000004, "shortPct": 47.699999999999996, "lsRatio": 1.0964},
        {"openDate": 1750331100, "longPct": 52.28, "shortPct": 47.72, "lsRatio": 1.0956},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
