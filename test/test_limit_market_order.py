import pytest

OK = 200


@pytest.mark.parametrize(
    "endpoint, expected_data",
    [
        (
            "/v2/marketOrderCount?coin=btC&timeframe=15m&limit=5&exchange=bitmex&bucket=1,2&startTime=1750743000",
            [{"openDate":1750743000,"buy":76.0,"sell":97.0,"total":173.0,"delta":-21.0},{"openDate":1750743900,"buy":75.0,"sell":77.0,"total":152.0,"delta":-2.0},{"openDate":1750744800,"buy":130.0,"sell":140.0,"total":270.0,"delta":-10.0},{"openDate":1750745700,"buy":53.0,"sell":67.0,"total":120.0,"delta":-14.0},{"openDate":1750746600,"buy":66.0,"sell":90.0,"total":156.0,"delta":-24.0}],
        ),
        (
            "/v2/marketOrderAverageSize?coin=btC&timeframe=5m&limit=5&exchange=bitmex,phemex&bucket=1,2&startTime=1750746300",
            [{"openDate":1750746300,"buy":192.12034888888797,"sell":179.92674460213473,"total":186.05335186191027,"delta":7.006205685315582},{"openDate":1750746600,"buy":198.92046087257557,"sell":173.01708701891175,"total":186.45474655117323,"delta":19.929598770556915},{"openDate":1750746900,"buy":198.31700045057264,"sell":165.48730563725493,"total":183.37221227313256,"delta":32.70540023802394},{"openDate":1750747200,"buy":211.14824310643507,"sell":159.21803744603162,"total":188.97240290738887,"delta":52.99012784002219},{"openDate":1750747500,"buy":226.09214169543134,"sell":171.01042490670537,"total":200.89173296249382,"delta":44.413944814671865}],
        ),
    ],
    ids=["validate_marketOrderCount", "validate_marketOrderAverageSize"],
)

def test_limit_market_order(client, headers, endpoint, expected_data):
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
