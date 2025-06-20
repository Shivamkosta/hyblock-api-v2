OK = 200


def test_oi_profile_tool(client, headers):
    endpoint = "/v2/openInterestProfile?coin=btC&lookback=qtr&exchange=bybitcoinmargin&precision=0&profileType=openpositionS"
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK


def test_volume_profile_tool(client, headers):
    endpoint = "/v2/volumeProfile?coin=btc&lookback=mo&exchange=binancestable&precision=0&profileType=volume"
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
