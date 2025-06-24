import pytest

OK = 200


@pytest.mark.parametrize(
    "endpoint, expected_data",
    [
        (
            "/v2/whaleRetailDelta?exchange=okx&coin=btc&timeframe=5m&limit=5&startTime=1741672800",
            [
                {"openDate": 1741672800, "whaleRetailDelta": -35.16020671834626},
                {"openDate": 1741673100, "whaleRetailDelta": -35.16020671834626},
                {"openDate": 1741673400, "whaleRetailDelta": -35.093264248704656},
                {"openDate": 1741673700, "whaleRetailDelta": -35.02597402597402},
                {"openDate": 1741674000, "whaleRetailDelta": -35.16020671834626},
            ],
        ),
        (
            "/v2/anchoredWhaleRetailDelta?exchange=binancestable&coin=btc&timeframe=15m&limit=5&anchor=1h&startTime=1750680900",
            [{"openDate":1750680900,"cumulativeWhaleRetailDelta":0.05999999999999517},{"openDate":1750681800,"cumulativeWhaleRetailDelta":-0.21999999999999176},{"openDate":1750682700,"cumulativeWhaleRetailDelta":-0.980000000000004},{"openDate":1750683600,"cumulativeWhaleRetailDelta":0.0},{"openDate":1750684500,"cumulativeWhaleRetailDelta":0.37000000000000455}],
        ),
    ],
    ids=["validate_whaleRetailDelta", "validate_anchoredWhaleRetailDelta"],
)

def test_whale_retail(client, headers, endpoint, expected_data):
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert data == expected_data
