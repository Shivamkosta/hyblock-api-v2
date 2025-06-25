OK = 200


def test_klines(client, headers):
    endpoint = "v2/klines?exchange=bybitcoinmargin&limit=5 &startTime=1750843080&coin=eth&timeframe=1M"
    expected_data = [{"openDate":1750843080,"open":2442.4,"close":2443.24,"high":2443.24,"low":2441.64},{"openDate":1750843140,"open":2443.24,"close":2443.31,"high":2443.31,"low":2442.41},{"openDate":1750843200,"open":2443.31,"close":2445.6,"high":2445.89,"low":2443.31},{"openDate":1750843260,"open":2445.6,"close":2445.01,"high":2445.99,"low":2444.71},{"openDate":1750843320,"open":2445.01,"close":2446.61,"high":2446.61,"low":2445.01}]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
