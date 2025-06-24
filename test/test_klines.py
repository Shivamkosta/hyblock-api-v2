OK = 200


def test_klines(client, headers):
    endpoint = "/v2/klines?exchange=bybitcoinmargin&limit=5 &startTime=1750253520&coin=btC&timeframe=1M"
    expected_data = [
        {"openDate": 1750253520, "open": 104013.0, "close": 103911.8, "high": 104045.8, "low": 103866.0},
        {"openDate": 1750253580, "open": 103911.8, "close": 103908.2, "high": 103974.8, "low": 103898.5},
        {"openDate": 1750253640, "open": 103908.2, "close": 103937.7, "high": 103937.9, "low": 103801.1},
        {"openDate": 1750253700, "open": 103937.7, "close": 104099.9, "high": 104100.0, "low": 103937.7},
        {"openDate": 1750253760, "open": 104099.9, "close": 104218.7, "high": 104252.0, "low": 104078.0},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
