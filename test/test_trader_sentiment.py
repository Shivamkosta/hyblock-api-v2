OK = 200


def test_trader_sentiment(client, headers):
    endpoint = "/v2/traderSentimentGap?exchange=binancecoinmargin&coin=btC&timeframe=5m&limit=5&startTime=1750330200"
    expected_data = [
        {"openDate": 1750330200, "trader_sentiment_gap": -3.20000000000001},
        {"openDate": 1750330500, "trader_sentiment_gap": -3.2124999999999986},
        {"openDate": 1750330800, "trader_sentiment_gap": -3.2250000000000014},
        {"openDate": 1750331100, "trader_sentiment_gap": -3.187499999999993},
        {"openDate": 1750331400, "trader_sentiment_gap": -3.200000000000003},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
