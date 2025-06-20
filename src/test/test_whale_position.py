OK = 200


def test_whale_position(client, headers):
    endpoint = "/v2/whalePositionDominance?exchange=binancestable&coin=btC&timeframe=5m&limit=5&startTime=1750330800"
    expected_data = [
        {"openDate": 1750330800, "whale_position_dominance": 7.199999999999996},
        {"openDate": 1750331100, "whale_position_dominance": 7.229999999999997},
        {"openDate": 1750331400, "whale_position_dominance": 7.229999999999997},
        {"openDate": 1750331700, "whale_position_dominance": 7.239999999999995},
        {"openDate": 1750332000, "whale_position_dominance": 7.209999999999994},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert data == expected_data
