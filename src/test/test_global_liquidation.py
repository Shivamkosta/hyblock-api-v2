OK = 200


def test_global_liquidation(client, headers):
    endpoint = "/v2/liquidation?exchange=binancestable&coin=btc&timeframe=15m&limit=5&bucket=1,2&startTime=1750247100"
    expected_data = [
        {"openDate": 1750247100, "longLiquidation": 0.0, "shortLiquidation": 4188.3085},
        {"openDate": 1750248000, "longLiquidation": 0.0, "shortLiquidation": 104.8391},
        {"openDate": 1750248900, "longLiquidation": 209.17600000000002, "shortLiquidation": 0.0},
        {"openDate": 1750249800, "longLiquidation": 0.0, "shortLiquidation": 0.0},
        {"openDate": 1750250700, "longLiquidation": 1149.4431999999997, "shortLiquidation": 0.0},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
