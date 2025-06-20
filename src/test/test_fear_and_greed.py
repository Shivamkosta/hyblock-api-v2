import pytest

OK = 200
INVALID_INPUT = 422


def test_fear_and_greed_data_validation(client, headers):
    endpoint = "/v2/fearAndGreed?timeframe=1d&limit=5&startTime=1749859200"
    expected_data = [
        {"openDate": 1749859200, "value": 63.0},
        {"openDate": 1749945600, "value": 60.0},
        {"openDate": 1750032000, "value": 61.0},
        {"openDate": 1750118400, "value": 68.0},
        {"openDate": 1750204800, "value": 52.0},
    ]
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data


@pytest.mark.parametrize(
    "query, expected_status_code",
    [({"t": "2m", "l": "5"}, 422), ({"t": "1m", "l": "51"}, 422)],
    ids=[
        "validate_timeframe",
        "validate_limit",
    ],
)
def test_fear_and_greed_query_validation(client, headers, query, expected_status_code):
    endpoint = f"/v2/fearAndGreed?timeframe={query['t']}&limit={query['l']}"
    response = client.get(endpoint, headers=headers)
    assert response.status_code == expected_status_code
