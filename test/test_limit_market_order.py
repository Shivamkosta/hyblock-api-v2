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
(
            "/v2/limitOrderCount?coin=eth&timeframe=1h&limit=5&exchange=deribit&bucket=1,2&startTime=1751864400",
            [{"openDate":1751864400,"buy":306.0,"sell":387.0,"total":693.0,"delta":-81.0},{"openDate":1751868000,"buy":329.0,"sell":381.0,"total":710.0,"delta":-52.0},{"openDate":1751871600,"buy":269.0,"sell":446.0,"total":715.0,"delta":-177.0},{"openDate":1751875200,"buy":87.0,"sell":175.0,"total":262.0,"delta":-88.0},{"openDate":1751878800,"buy":356.0,"sell":422.0,"total":778.0,"delta":-66.0}],
        ),
(
            "/v2/limitOrderAverageSize?coin=btC&timeframe=5m&limit=5&exchange=binancestable&bucket=1,2&startTime=1751881800",
            [{"openDate":1751881800,"buy":138.28937781456952,"sell":378.70565503597123,"total":214.06684387755104,"delta":-240.4162772214017},{"openDate":1751882100,"buy":349.9253023622047,"sell":242.11757622377633,"total":275.2691046004843,"delta":107.8077261384284},{"openDate":1751882400,"buy":255.60518270469183,"sell":192.06533883089767,"total":236.16994310344828,"delta":63.539843873794155},{"openDate":1751882700,"buy":258.69227385554444,"sell":114.66109371584702,"total":197.21657481049576,"delta":144.03118013969743},{"openDate":1751883000,"buy":135.22865119787048,"sell":77.60781824539097,"total":101.65918074074077,"delta":57.6208329524795}],
        ),
    ],
    ids=["validate_marketOrderCount", "validate_marketOrderAverageSize", "validate_limitOrderCount", "validate_limitOrderAverageSize"],
)

def test_limit_market_order(client, headers, endpoint, expected_data):
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
