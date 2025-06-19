OK = 200


def test_whale_retail(client, headers):
    endpoint = "/v2/whaleRetailDelta?exchange=okx&coin=btc&timeframe=5m&limit=5&startTime=1741672800"
    expected_data = [
        {"openDate": 1741672800, "whaleRetailDelta": -35.16020671834626},
        {"openDate": 1741673100, "whaleRetailDelta": -35.16020671834626},
        {"openDate": 1741673400, "whaleRetailDelta": -35.093264248704656},
        {"openDate": 1741673700, "whaleRetailDelta": -35.02597402597402},
        {"openDate": 1741674000, "whaleRetailDelta": -35.16020671834626},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert data == expected_data
