OK = 200


def test_globalaccounts(client, headers):
    endpoint = "/v2/globalAccounts?exchange=binancestable&coin=btc&timeframe=5m&limit=5&startTime=1750249800"
    expected_data = [
        {"openDate": 1750249800, "longPct": 50.73, "shortPct": 49.27, "lsRatio": 1.0296},
        {"openDate": 1750250100, "longPct": 50.64999999999999, "shortPct": 49.35, "lsRatio": 1.0263},
        {"openDate": 1750250400, "longPct": 50.470000000000006, "shortPct": 49.53, "lsRatio": 1.019},
        {"openDate": 1750250700, "longPct": 50.46000000000001, "shortPct": 49.54, "lsRatio": 1.0186},
        {"openDate": 1750251000, "longPct": 50.43, "shortPct": 49.57, "lsRatio": 1.0173},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
