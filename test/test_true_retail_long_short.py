OK = 200


def test_true_retail(client, headers):
    endpoint = "/v2/trueRetailLongShort?exchange=binancestable&coin=btc&timeframe=5m&limit=5&startTime=1750330200"
    expected_data = [
        {"openDate": 1750330200, "longPct": 49.834999999999994, "shortPct": 50.165000000000006},
        {"openDate": 1750330500, "longPct": 49.83749999999999, "shortPct": 50.16250000000001},
        {"openDate": 1750330800, "longPct": 49.824999999999996, "shortPct": 50.175000000000004},
        {"openDate": 1750331100, "longPct": 49.79249999999999, "shortPct": 50.20750000000001},
        {"openDate": 1750331400, "longPct": 49.742499999999986, "shortPct": 50.257500000000014},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
