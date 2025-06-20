OK = 200


def test_toc(client, headers):
    endpoint = "/v2/transferOfContracts?coin=btc&timeframe=5m&limit=5&exchange=binancestable&startTime=1750319400"
    expected_data = [
        {"openDate": 1750319400, "transfer_of_contracts": 8646169.00289862},
        {"openDate": 1750319700, "transfer_of_contracts": 28139203.665203728},
        {"openDate": 1750320000, "transfer_of_contracts": 18029607.46839925},
        {"openDate": 1750320300, "transfer_of_contracts": 12200956.232396323},
        {"openDate": 1750320600, "transfer_of_contracts": 23681204.527498055},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
