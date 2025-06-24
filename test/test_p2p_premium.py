OK = 200


def test_p2p_premium(client, headers):
    endpoint = "/v2/stablecoinPremiumP2P?timeframe=15m&limit=5&startTime=1750315500"
    expected_data = [
        {"openDate": 1750315500, "usdcPremium": -0.20999999999999375, "usdtPremium": -0.4899999999999949},
        {"openDate": 1750316400, "usdcPremium": -0.20999999999999375, "usdtPremium": -0.4899999999999949},
        {"openDate": 1750317300, "usdcPremium": -0.28000000000000114, "usdtPremium": -0.4899999999999949},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    for idx, item in enumerate(expected_data):
        assert item == data[idx]
