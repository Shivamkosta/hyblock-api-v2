import pytest

OK = 200


@pytest.mark.parametrize(
    "endpoint, expected_data",
    [
        (
            "/v2/averageLeverageUsed?coin=btc&timeframe=5m&limit=5&exchange=okx&startTime=1750329900",
            [
                {"openDate": 1750329900, "avgLongLev": 11.389521640091116, "avgShortLev": 11.49425287356322},
                {"openDate": 1750330200, "avgLongLev": 11.337868480725623, "avgShortLev": 11.560693641618498},
                {"openDate": 1750330500, "avgLongLev": 11.389521640091116, "avgShortLev": 11.49425287356322},
                {"openDate": 1750330800, "avgLongLev": 11.350737797956867, "avgShortLev": 11.547344110854503},
                {"openDate": 1750331100, "avgLongLev": 11.350737797956867, "avgShortLev": 11.547344110854503},
            ],
        ),
        (
            "/v2/averageLeverageDelta?coin=eth&timeframe=1h&limit=5&exchange=okx&startTime=1750662000",
            [
                {"openDate": 1750662000, "avgLevDelta": -13.070289110326645},
                {"openDate": 1750665600, "avgLevDelta": -4.245569108430487},
                {"openDate": 1750669200, "avgLevDelta": 12.98076923076923},
                {"openDate": 1750672800, "avgLevDelta": 10.409889394925182},
                {"openDate": 1750676400, "avgLevDelta": 8.391218374486641},
            ],
        ),
    ],
    ids=["validate_averageLeverageUsed", "validate_averageLeverageDelta"],
)
def test_top_trader_avg_lvg(client, headers, endpoint, expected_data):
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
