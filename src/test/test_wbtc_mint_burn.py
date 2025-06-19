OK = 200


def test_wbtc_mint_burn(client, headers):
    endpoint = "/v2/wbtcMintBurn?timeframe=1d&limit=500&member=all&startTime=1707696000"
    expected_data = [
        {"openDate": 1707696000, "mint": 0.0, "burn": 87200000000.0},
        {"openDate": 1708905600, "mint": 0.0, "burn": 5600000000.0},
        {"openDate": 1709078400, "mint": 0.0, "burn": 50500000000.0},
        {"openDate": 1709164800, "mint": 0.0, "burn": 51500000000.0},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    for idx, item in enumerate(expected_data):
        assert item == data[idx]
