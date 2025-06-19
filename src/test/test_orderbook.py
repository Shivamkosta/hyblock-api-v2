OK = 200


def test_orderbook(client, headers):
    endpoint = "/v2/bidAskDelta?exchange=binancestable&coin=btc&timeframe=1m&limit=5&depth=1,2&marketTypes=ALL&startTime=1750327140"
    expected_data = [
        {"openDate": 1750327140, "bidAskDelta": 17070672.96970421},
        {"openDate": 1750327200, "bidAskDelta": 11288712.116301179},
        {"openDate": 1750327260, "bidAskDelta": 30849476.252203435},
        {"openDate": 1750327320, "bidAskDelta": 29285472.54710251},
        {"openDate": 1750327380, "bidAskDelta": 29033282.034401596},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert data == expected_data
