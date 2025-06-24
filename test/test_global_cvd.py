import pytest

OK = 200


@pytest.mark.parametrize(
    "endpoint, expected_data",
    [
        (
            "/v2/buyVolume?exchange=binancestable&coin=btc&timeframe=5m&limit=5&bucket=1,2&startTime=1750250100",
            [
                {"openDate": 1750250100, "buyVolume": 143859.9779},
                {"openDate": 1750250400, "buyVolume": 125288.10079999999},
                {"openDate": 1750250700, "buyVolume": 146468.19329999998},
                {"openDate": 1750251000, "buyVolume": 124555.21480000002},
                {"openDate": 1750251300, "buyVolume": 108544.5953},
            ],
        ),
        (
            "v2/sellVolume?exchange=binancestable,bitmex&coin=btc&timeframe=1h&limit=5&bucket=all&startTime=1750658400",
            [
                {"openDate": 1750658400, "sellVolume": 521636385.98520356},
                {"openDate": 1750662000, "sellVolume": 242337870.56400046},
                {"openDate": 1750665600, "sellVolume": 228315550.74630153},
                {"openDate": 1750669200, "sellVolume": 363242903.60769916},
                {"openDate": 1750672800, "sellVolume": 260593212.9365997},
            ],
        ),
        (
            "v2/volumeDelta?exchange=binancestable,bybitcoinmargin&coin=btc&timeframe=15m&limit=5&bucket=all&startTime=1750671900",
            [
                {"openDate": 1750671900, "volumeDelta": 14161124.364099998},
                {"openDate": 1750672800, "volumeDelta": -29014252.50409995},
                {"openDate": 1750673700, "volumeDelta": -13267335.42400001},
                {"openDate": 1750674600, "volumeDelta": -38483189.18069994},
                {"openDate": 1750675500, "volumeDelta": 22479447.872100003},
            ],
        ),
        (
            "v2/anchoredCVD?exchange=binancestable,bybitcoinmargin&coin=btc&timeframe=15m&limit=5&bucket=all&startTime=1750671900&anchor=1h",
            [
                {"openDate": 1750671900, "cumulativeDelta": -21882165.44229998},
                {"openDate": 1750672800, "cumulativeDelta": -29014252.50409995},
                {"openDate": 1750673700, "cumulativeDelta": -42281587.92809996},
                {"openDate": 1750674600, "cumulativeDelta": -80764777.1087999},
                {"openDate": 1750675500, "cumulativeDelta": -58285329.2366999},
            ],
        ),
    ],
    ids=["validate_buyVolume", "validate_sellVolume", "validate_volumeDelta", "validate_anchoredCVD"],
)
def test_global_cvd(client, headers, endpoint, expected_data):
    response = client.get(endpoint, headers=headers)
    assert response.status_code == OK
    data = response.json()["data"]
    assert expected_data == data
