OK = 200


def test_trollbox(client, headers):
    endpoint = "/v2/trollbox?user=all&timeframe=4h&limit=1000&startTime=1736035200"
    expected_data = [{"openDate": 1736035200, "long": 50100.0, "short": 0.0}, {"openDate": 1736078400, "long": 12000.0, "short": 0.0}]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    for idx, item in enumerate(expected_data):
        assert item == data[idx]
