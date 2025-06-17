from fastapi.testclient import TestClient

from src.app.main import app

client = TestClient(app)
OK = 200


def test_bvol_dvol_tracker():
    headers = {
        "Authorization": "Bearer eyJraWQiOiJNRTJEZmdCeThRZWQ3WmdlcUdlYjJMNTkwd2tXc2tIdzE5S2k5VVZreXhVPSIsImFsZyI6IlJTMjU2In0.eyJzdWIiOiIzOXRocDd1b3ZyczFxOHAxOXMxMTZ0cWprYiIsInRva2VuX3VzZSI6ImFjY2VzcyIsInNjb3BlIjoiYXBpXC9wcm9mZXNzaW9uYWwtcGxhbi1hcGkiLCJhdXRoX3RpbWUiOjE3NTAwNzY3NDcsImlzcyI6Imh0dHBzOlwvXC9jb2duaXRvLWlkcC51cy1lYXN0LTIuYW1hem9uYXdzLmNvbVwvdXMtZWFzdC0yX0d1aFF2ck9nZyIsImV4cCI6MTc1MDA4NzU0NywiaWF0IjoxNzUwMDc2NzQ3LCJ2ZXJzaW9uIjoyLCJqdGkiOiIzY2QwZTNkMC0wZjAzLTRjZTMtOTlhMS1mYWJkMWMzNzExNGMiLCJjbGllbnRfaWQiOiIzOXRocDd1b3ZyczFxOHAxOXMxMTZ0cWprYiJ9.PNIPrRXFF0Dj82mdx8jtRhbBU93wEbjS7USHVFtj1F_OV-0yCc-C2L3hLQeDB3Dk_UF9MDd2ruxRwvrN4QSZKv5QRXtZSWa6sNmhvrjeQIsmlQg4UsxSLajiJYSpzC1jFcnhDVCvNqKOgFHtrO4luKjdfiqHNEyW_7jlScQZftpTnNEWKoM6nE7w3pTiTQrmGM2Iwtdq8ECcl3Mqom7NCwerWfw_c1rHRmEb2uS6Ima5g7AoEQ0vmHKLxlvpvrMOfvao-lnEZG_5JUBeyx9zlUZZd2K3zNq1KT710RXQ3rfJP1GHViFddeib9ze47BwHjxHFeRESWCWEQX55vz2v5g",
        "x-api-key": "UaAXvhVGdF8sVttUJaQEl61xiUkOQEUmadglndpU",
    }
    expected_data = [
        {"open": 42.64813355, "high": 42.65370475, "low": 42.61232352, "close": 42.65370475, "openDate": 1750074300},
        {"open": 42.65370475, "high": 42.78318593, "low": 42.65396792, "close": 42.78308862, "openDate": 1750075200},
        {"open": 42.78308862, "high": 42.89702414, "low": 42.78252188, "close": 42.89702414, "openDate": 1750076100},
        {"open": 42.89702414, "high": 43.0753393, "low": 42.89728338, "close": 43.0753393, "openDate": 1750077000},
        {"open": 43.0753393, "high": 43.15107544, "low": 43.07541592, "close": 43.15039261, "openDate": 1750077900},
    ]
    response = client.get("v2/bvol?exchange=binancestable&coin=btc&timeframe=15m&limit=5&startTime=1750074300&sort=asc", headers=headers)
    assert response.status_code == OK
    response_data = response.json()

    for resp, exp in zip(response_data["data"], expected_data):
        assert resp["openDate"] == exp["openDate"]
        assert float(resp["open"]) == exp["open"]
        assert float(resp["high"]) == exp["high"]
        assert float(resp["low"]) == exp["low"]
        assert float(resp["close"]) == exp["close"]
