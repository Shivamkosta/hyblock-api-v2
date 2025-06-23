import pytest

OK = 200


@pytest.mark.parametrize(
    "endpoint, expected_data",
    [
        (
            "v2/bidAsk?exchange=binancestable&coin=btc&timeframe=5m&limit=5&depth=0,5&marketTypes=all&startTime=1750676100",
            [
                {"openDate": 1750676100, "bid": 789834711.6204016, "ask": 715580402.2451988},
                {"openDate": 1750676400, "bid": 788677035.6069014, "ask": 721460880.9934975},
                {"openDate": 1750676700, "bid": 803655309.9626037, "ask": 727154411.5322962},
                {"openDate": 1750677000, "bid": 799263611.2210991, "ask": 704294991.200697},
                {"openDate": 1750677300, "bid": 802951339.0140003, "ask": 719029011.7700976},
            ],
        ),
        (
            "/v2/bidAskDelta?exchange=binancestable&coin=btc&timeframe=1m&limit=5&depth=1,2&marketTypes=ALL&startTime=1750327140",
            [
                {"openDate": 1750327140, "bidAskDelta": 17070672.96970421},
                {"openDate": 1750327200, "bidAskDelta": 11288712.116301179},
                {"openDate": 1750327260, "bidAskDelta": 30849476.252203435},
                {"openDate": 1750327320, "bidAskDelta": 29285472.54710251},
                {"openDate": 1750327380, "bidAskDelta": 29033282.034401596},
            ],
        ),
        (
            "/v2/bidAskRatioDiff?exchange=binancestable,bitmex&coin=btc&timeframe=15m&startTime=1750672800&limit=5&depth=0,5&marketTypes=all",
            [
                {"openDate": 1750672800, "bidAskRatioDiff": 0.0039074365990513504},
                {"openDate": 1750673700, "bidAskRatioDiff": -0.001962731146277513},
                {"openDate": 1750674600, "bidAskRatioDiff": -0.004222182530173757},
                {"openDate": 1750675500, "bidAskRatioDiff": -0.017364735668985498},
                {"openDate": 1750676400, "bidAskRatioDiff": 0.013984877618957448},
            ],
        ),
        (
            "/v2/bidAskRatio?exchange=binancestable,bitmex,bybitcoinmargin&coin=btc&timeframe=1h&limit=5&depth=0,5&marketTypes=all&startTime=1750658400",
            [
                {"openDate": 1750658400, "bidAskRatio": 0.0642674012450088},
                {"openDate": 1750662000, "bidAskRatio": 0.044455429272149044},
                {"openDate": 1750665600, "bidAskRatio": 0.03438916202581574},
                {"openDate": 1750669200, "bidAskRatio": 0.06917178185943475},
                {"openDate": 1750672800, "bidAskRatio": 0.04934655106629807},
            ],
        ),
        (
            "/v2/bidsAskSpread?exchange=bitfinex&coin=btc&timeframe=4h&limit=5&startTime=1750593600",
            [
                {"openDate": 1750593600, "max": 100.0, "avgSpread": 37.85777176578833},
                {"openDate": 1750608000, "max": 100.0, "avgSpread": 12.429153126989833},
                {"openDate": 1750622400, "max": 100.0, "avgSpread": 29.743872004078813},
                {"openDate": 1750636800, "max": 100.0, "avgSpread": 100.0},
                {"openDate": 1750651200, "max": 100.0, "avgSpread": 100.0},
            ],
        ),
        (
            "/v2/combinedBook?exchange=coinbase&coin=btc&timeframe=1d&limit=5&startTime=1750204800",
            [
                {"openDate": 1750204800, "combinedBook": 151943836.4961574},
                {"openDate": 1750291200, "combinedBook": 152970363.86819705},
                {"openDate": 1750377600, "combinedBook": 110680065.08079101},
                {"openDate": 1750464000, "combinedBook": 95829866.62864974},
                {"openDate": 1750550400, "combinedBook": 76483318.00871582},
            ],
        ),
    ],
    ids=["validate_bidAsk", "validate_bidAskDelta", "validate_bidAskRatioDiff", "validate_bidAskRatio", "validate_bidsAskSpread", "validate_combinedBook"],
)
def test_orderbook(client, headers, endpoint, expected_data):
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert data == expected_data
