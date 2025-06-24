import pytest

OK = 200

@pytest.mark.parametrize(
    "endpoint, expected_data",
    [
        (
            "/v2/fundingRate?exchange=bitmex&coin=btc&timeframe=1m&limit=5&aggregationType=sum&startTime=1750250820",
            [
                {"openDate": 1750250820, "fundingRate": -0.0157, "indicativeFundingRate": -0.0084},
                {"openDate": 1750250880, "fundingRate": -0.0157, "indicativeFundingRate": -0.0086},
                {"openDate": 1750250940, "fundingRate": -0.0157, "indicativeFundingRate": -0.0088},
                {"openDate": 1750251000, "fundingRate": -0.0157, "indicativeFundingRate": -0.0088},
                {"openDate": 1750251060, "fundingRate": -0.0157, "indicativeFundingRate": -0.009},
            ],
        )
    ],
    ids=["validate_fundingRate"],
)
def test_fundingrate(client, headers, endpoint, expected_data):
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
