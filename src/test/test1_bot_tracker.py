from fastapi.testclient import TestClient

from src.app.main import app

client = TestClient(app)
OK = 200


def test_bot_tracker():
    headers = {
        "Authorization": "Bearer eyJraWQiOiJNRTJEZmdCeThRZWQ3WmdlcUdlYjJMNTkwd2tXc2tIdzE5S2k5VVZreXhVPSIsImFsZyI6IlJTMjU2In0.eyJzdWIiOiIzOXRocDd1b3ZyczFxOHAxOXMxMTZ0cWprYiIsInRva2VuX3VzZSI6ImFjY2VzcyIsInNjb3BlIjoiYXBpXC9wcm9mZXNzaW9uYWwtcGxhbi1hcGkiLCJhdXRoX3RpbWUiOjE3NTAwNzY3NDcsImlzcyI6Imh0dHBzOlwvXC9jb2duaXRvLWlkcC51cy1lYXN0LTIuYW1hem9uYXdzLmNvbVwvdXMtZWFzdC0yX0d1aFF2ck9nZyIsImV4cCI6MTc1MDA4NzU0NywiaWF0IjoxNzUwMDc2NzQ3LCJ2ZXJzaW9uIjoyLCJqdGkiOiIzY2QwZTNkMC0wZjAzLTRjZTMtOTlhMS1mYWJkMWMzNzExNGMiLCJjbGllbnRfaWQiOiIzOXRocDd1b3ZyczFxOHAxOXMxMTZ0cWprYiJ9.PNIPrRXFF0Dj82mdx8jtRhbBU93wEbjS7USHVFtj1F_OV-0yCc-C2L3hLQeDB3Dk_UF9MDd2ruxRwvrN4QSZKv5QRXtZSWa6sNmhvrjeQIsmlQg4UsxSLajiJYSpzC1jFcnhDVCvNqKOgFHtrO4luKjdfiqHNEyW_7jlScQZftpTnNEWKoM6nE7w3pTiTQrmGM2Iwtdq8ECcl3Mqom7NCwerWfw_c1rHRmEb2uS6Ima5g7AoEQ0vmHKLxlvpvrMOfvao-lnEZG_5JUBeyx9zlUZZd2K3zNq1KT710RXQ3rfJP1GHViFddeib9ze47BwHjxHFeRESWCWEQX55vz2v5g",
        "x-api-key": "UaAXvhVGdF8sVttUJaQEl61xiUkOQEUmadglndpU",
    }
    expected_data = [
        {"openDate": 1750077300, "totalBotTrade": 40, "buy": 28, "sell": 12, "delta": 16, "total": 40},
        {"openDate": 1750077600, "totalBotTrade": 52, "buy": 32, "sell": 20, "delta": 12, "total": 52},
        {"openDate": 1750077900, "totalBotTrade": 44, "buy": 29, "sell": 15, "delta": 14, "total": 44},
        {"openDate": 1750078200, "totalBotTrade": 32, "buy": 17, "sell": 15, "delta": 2, "total": 32},
        {"openDate": 1750078500, "totalBotTrade": 37, "buy": 8, "sell": 29, "delta": -21, "total": 37},
    ]
    response = client.get("/v2/botTracker?exchange=binancestable&coin=btC&timeframe=5m&limit=5&startTime=1750077300&marketTypes=all", headers=headers)
    assert response.status_code == OK
    response_data = response.json()

    for resp, exp in zip(response_data["data"], expected_data):
        assert resp["openDate"] == exp["openDate"]
        assert int(resp["total"]) == exp["total"]
        assert int(resp["buy"]) == exp["buy"]
        assert int(resp["sell"]) == exp["sell"]
        assert int(resp["delta"]) == exp["delta"]
