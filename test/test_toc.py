import pytest

OK = 200


@pytest.mark.parametrize(
    "endpoint, expected_data",
    [
        (
            "/v2/transferOfContracts?coin=btc&timeframe=5m&limit=5&exchange=binancestable&startTime=1750319400",
            [
                {"openDate": 1750319400, "transfer_of_contracts": 8646169.00289862},
                {"openDate": 1750319700, "transfer_of_contracts": 28139203.665203728},
                {"openDate": 1750320000, "transfer_of_contracts": 18029607.46839925},
                {"openDate": 1750320300, "transfer_of_contracts": 12200956.232396323},
                {"openDate": 1750320600, "transfer_of_contracts": 23681204.527498055},
            ],
        ),
        (
            "/v2/participationRatio?coin=btc&timeframe=1d&limit=5&exchange=bybitcoinmargin&startTime=1750204800",
            [
                {"openDate": 1750204800, "participation_ratio": 0.019240600198491407},
                {"openDate": 1750291200, "participation_ratio": 0.11304285017690974},
                {"openDate": 1750377600, "participation_ratio": 0.09632604772723095},
                {"openDate": 1750464000, "participation_ratio": -0.1051939137428901},
                {"openDate": 1750550400, "participation_ratio": -0.04073806683478108},
            ],
        ),
    ],
    ids=["validate_transferOfContracts", "validate_participationRatio"],
)
def test_toc(client, headers, endpoint, expected_data):
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
