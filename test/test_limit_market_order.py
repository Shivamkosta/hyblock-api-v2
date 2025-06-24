OK = 200


def test_limit_market_order(client, headers):
    endpoint = "/v2/marketOrderCount?coin=btC&timeframe=1M&limit=5&exchange=binanceSTABLE&bucket=1,2&startTime=1750318500"
    expected_data = [
        {"openDate": 1750318500, "buy": 71.0, "sell": 55.0, "total": 126.0, "delta": 16.0},
        {"openDate": 1750318560, "buy": 71.0, "sell": 27.0, "total": 98.0, "delta": 44.0},
        {"openDate": 1750318620, "buy": 61.0, "sell": 33.0, "total": 94.0, "delta": 28.0},
        {"openDate": 1750318680, "buy": 78.0, "sell": 18.0, "total": 96.0, "delta": 60.0},
        {"openDate": 1750318740, "buy": 69.0, "sell": 25.0, "total": 94.0, "delta": 44.0},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
