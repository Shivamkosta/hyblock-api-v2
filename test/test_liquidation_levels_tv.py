OK = 200


def test_liquidation_levels_tv(client, headers):
    endpoint = "/v2/liquidationLevelsTV?exchange=binancestable&coin=btc&openDurationInDays=9&tier=1&oidv=-0.09,0.08&timestamp=1750855260&leverage=high&position=long"
    expected_data = [{"timestamp":1750855260,"creationDate":1750696680,"tier":1,"price":99397.4,"leverage":"high","side":"long","openDurationInMinutes":2643},{"timestamp":1750855260,"creationDate":1750716360,"tier":1,"price":104043.7,"leverage":"high","side":"long","openDurationInMinutes":2315}],
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert data == expected_data
