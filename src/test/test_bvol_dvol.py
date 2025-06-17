OK = 200


def test_bvol_dvol(client, headers):
    endpoint = "/v2/bvol?exchange=binancestable&coin=btc&timeframe=15m&limit=5&startTime=1750074300&sort=asc"
    expected_data = [
        {"open": 42.64813355, "high": 42.65370475, "low": 42.61232352, "close": 42.65370475, "openDate": 1750074300},
        {"open": 42.65370475, "high": 42.78318593, "low": 42.65396792, "close": 42.78308862, "openDate": 1750075200},
        {"open": 42.78308862, "high": 42.89702414, "low": 42.78252188, "close": 42.89702414, "openDate": 1750076100},
        {"open": 42.89702414, "high": 43.0753393, "low": 42.89728338, "close": 43.0753393, "openDate": 1750077000},
        {"open": 43.0753393, "high": 43.15107544, "low": 43.07541592, "close": 43.15039261, "openDate": 1750077900},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]

    for resp, exp in zip(data, expected_data):
        assert resp["openDate"] == exp["openDate"]
        for key in ["open", "high", "low", "close"]:
            assert float(resp[key]) == exp[key], f"{key} mismatch"
