import pytest

OK = 200


@pytest.mark.parametrize(
    "endpoint, expected_data",
    [
        (
            "/v2/liquidationLevels?coin=btC&exchange=binancestable&leverage=25&position=long&timestamp=1750318920",
            [
                {"timestamp": 1750318920, "creationDate": 1749919800, "size": 40267711.14, "price": 100699.86,
                 "leverage": "25", "side": "long", "openDuration": 6652},
                {"timestamp": 1750318920, "creationDate": 1749919860, "size": 37706723.96, "price": 100672.3,
                 "leverage": "25", "side": "long", "openDuration": 6651},
            ],
        ),
        (
            "/v2/cumulativeLiqLevel?timestamp=1750748580&leverage=25&position=long&coin=btc&exchange=bybitcoinmargin",
            [{"timestamp":1750748580,"totalLongLiquidationSize":497468339.0,"totalLongLiquidationCount":146.0,"totalShortLiquidationSize":0.0,"totalShortLiquidationCount":0.0,"totalSizeLiquidationDelta":497468339.0,"totalCountLiquidationDelta":146.0}],
        ),
    ],
    ids=["validate_liquidationLevels", "validate_cumulativeLiqLevel"],
)
def test_liquidation_levels_tool(client, headers, endpoint, expected_data):
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    liq_levels = endpoint.split("?")[0]
    if liq_levels == "/v2/liquidationLevels":
        for idx, item in enumerate(expected_data):
            assert item == data[idx]
    else:
        assert data == expected_data
