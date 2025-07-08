from src.app.controllers.indicators.slippage import aggregate
from types import SimpleNamespace


sample_aggregated_data = [[{'high': 3.8000000000029104, 'total': 19.60000000000582, 'sellhigh': 0.0, 'selltotal': 0.0, 'buyhigh': 3.8000000000029104, 'buytotal': 19.60000000000582, 'openDate': 1751880900}, {'high': 4.30000000000291, 'total': 33.10000000004948, 'sellhigh': 0.9000000000087311, 'selltotal': 2.1000000000203727, 'buyhigh': 4.30000000000291, 'buytotal': 31.000000000029104, 'openDate': 1751880960}, {'high': 1.7000000000116415, 'total': 9.100000000020373, 'sellhigh': 1.4000000000087311, 'selltotal': 1.4000000000087311, 'buyhigh': 1.7000000000116415, 'buytotal': 7.7000000000116415, 'openDate': 1751881020}]]
expected_data = [{'openDate': 1751880900, 'high': 3.8000000000029104, 'max': 3.8000000000029104, 'total': 19.60000000000582}, {'openDate': 1751880960, 'high': 4.30000000000291, 'max': 4.30000000000291, 'total': 33.10000000004948}, {'openDate': 1751881020, 'high': 1.7000000000116415, 'max': 1.7000000000116415, 'total': 9.100000000020373}]

def test_slippage_aggregate_data():
    params = SimpleNamespace(tradeType=SimpleNamespace(value="all"))
    result = aggregate(sample_aggregated_data, {"startTime": 1751880900, "endTime": 1751881020, "interval": 60}, params)
    assert result == expected_data
