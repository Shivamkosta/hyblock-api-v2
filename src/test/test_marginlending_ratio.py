OK = 200


def test_marginlending_ratio(client, headers):
    endpoint = "/v2/marginLendingRatio?exchange=okx&coin=btc&timeframe=5m&limit=5&startTime=1750317900"
    expected_data = [
        {"openDate": 1750317900, "marginLendingRatio": 5.1803},
        {"openDate": 1750318200, "marginLendingRatio": 5.1817},
        {"openDate": 1750318500, "marginLendingRatio": 5.1808},
        {"openDate": 1750318800, "marginLendingRatio": 5.1812},
        {"openDate": 1750319100, "marginLendingRatio": 5.1813},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK, response.json()
    data = response.json()["data"]
    assert expected_data == data
