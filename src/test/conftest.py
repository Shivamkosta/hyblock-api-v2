import pytest
from fastapi.testclient import TestClient

from src.app.main import app


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture
def headers():
    return {
        "Authorization": (
            "Bearer eyJraWQiOiJNRTJEZmdCeThRZWQ3WmdlcUdlYjJMNTkwd2tXc2tIdzE5S2k5VVZreXhVPSIsImFsZyI6IlJTMjU2In0."
            "eyJzdWIiOiIzOXRocDd1b3ZyczFxOHAxOXMxMTZ0cWprYiIsInRva2VuX3VzZSI6ImFjY2VzcyIsInNjb3BlIjoiYXBpXC9wcm9m"
            "ZXNzaW9uYWwtcGxhbi1hcGkiLCJhdXRoX3RpbWUiOjE3NTAxNjI3NTYsImlzcyI6Imh0dHBzOlwvXC9jb2duaXRvLWlkcC51cy1l"
            "YXN0LTIuYW1hem9uYXdzLmNvbVwvdXMtZWFzdC0yX0d1aFF2ck9nZyIsImV4cCI6MTc1MDE3MzU1NiwiaWF0IjoxNzUwMTYyNzU2"
            "LCJ2ZXJzaW9uIjoyLCJqdGkiOiJjNTU3NGY0ZS05ZmQ0LTQ3NzMtOTY4YS1hMjM2ZWM4NDE0YjIiLCJjbGllbnRfaWQiOiIzOXRo"
            "cDd1b3ZyczFxOHAxOXMxMTZ0cWprYiJ9.n3BcprK9LvXj4s8tEDm7S6yYu0raD61Gtf5NmdObAl-WJTa9e2mg5DpKQ-fUCC0RJU"
            "Ysrmpc9pbPhWKzbF6itW54wnrPqZlfHN1zKpV5Jw4fBCCyKodTuDIyM9aCNkquIdaMdYeX8QhjQORj2djSTyGpM6DqUkM3Ty1w87"
            "y68MToo3OksvanNuHDX-seWOkLMJWrywHa2iv7_uHnZB4rUaQId45PSEvrCMdJGVocckGhA3QFcYfU7cbGeS-bFgVKAxW6lZng07"
            "xcKRFmrLwOrDc-PBCckh1BWnzJe2aEgwvWukVucErxL-sI9Ep8_Hj2YcMMLu3ed0ouFE26H_AbDg"
        ),
        "x-api-key": "UaAXvhVGdF8sVttUJaQEl61xiUkOQEUmadglndpU",
    }
