import pytest

OK = 200


@pytest.mark.parametrize(
    "endpoint, expected_data",
    [
        (
            "/v2/pdLevels?coin=btc&timeframe=1d&limit=5&exchange=binancestable&startTime=1707177600",
            [
                {"openDate": 1707177600, "pdOpen": 42570.3, "pdHigh": 43580.0, "pdLow": 42235.1, "pdEq": 42907.55},
                {"openDate": 1707264000, "pdOpen": 42692.9, "pdHigh": 43378.8, "pdLow": 42559.8, "pdEq": 42969.3},
                {"openDate": 1707350400, "pdOpen": 43079.1, "pdHigh": 44388.0, "pdLow": 42763.4, "pdEq": 43575.7},
                {"openDate": 1707436800, "pdOpen": 44326.2, "pdHigh": 45600.0, "pdLow": 44306.8, "pdEq": 44953.4},
                {"openDate": 1707523200, "pdOpen": 45269.1, "pdHigh": 48230.3, "pdLow": 45218.1, "pdEq": 46724.2},
            ],
        ),
        (
            "/v2/pwLevels?coin=btc&timeframe=1d&limit=5&exchange=bybitcoinmargin&startTime=1750636800",
            [{"openDate": 1750636800, "pdOpen": 105558.2, "pdHigh": 108979.3, "pdLow": 98182.1, "pdEq": 103580.70000000001, "closeDate": 1751241600}],
        ),
        (
            "/v2/pmLevels?coin=btc&timeframe=1d&limit=50&exchange=bitmex&startTime=1748736000",
            [{"openDate": 1748736000, "pdOpen": 94135.8, "pdHigh": 111999.9, "pdLow": 93299.7, "pdEq": 102649.79999999999, "closeDate": 1751327940}],
        ),
    ],
    ids=["validate_pdLevels", "validate_pwLevels", "validate_pmLevels"],
)
def test_previous_levels(client, headers, endpoint, expected_data):
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    for idx, item in enumerate(expected_data):
        assert item == data[idx]
