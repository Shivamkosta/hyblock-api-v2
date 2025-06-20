OK = 200


def test_global_cvd(client, headers):
    endpoint = "/v2/buyVolume?exchange=binancestable&coin=btc&timeframe=5m&limit=5&bucket=1,2&startTime=1750250100"
    expected_data = [
        {"openDate": 1750250100, "buyVolume": 143859.9779},
        {"openDate": 1750250400, "buyVolume": 125288.10079999999},
        {"openDate": 1750250700, "buyVolume": 146468.19329999998},
        {"openDate": 1750251000, "buyVolume": 124555.21480000002},
        {"openDate": 1750251300, "buyVolume": 108544.5953},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
