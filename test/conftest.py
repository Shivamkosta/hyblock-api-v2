import os

import pytest
import requests
from dotenv import load_dotenv
from fastapi.testclient import TestClient

from src.app.core.config import settings
from src.app.main import app

load_dotenv(".env.test", override=True)

# Example: fetch secrets (or load dynamically later)
CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
X_API_KEY = os.getenv("X_API_KEY")

AUTH_URL = settings.amazon_auth_url
OK = 200


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


def get_access_token():
    params = {"grant_type": "client_credentials", "client_id": CLIENT_ID, "client_secret": CLIENT_SECRET, "response_type": "token"}

    response = requests.post(AUTH_URL, data=params, timeout=10)

    if response.status_code != OK:
        raise Exception(f"Failed to get token: {response.status_code}, {response.text}")

    data = response.json()
    return data["access_token"]


@pytest.fixture(scope="session")
def headers():
    token = get_access_token()
    return {
        "Authorization": f"Bearer {token}",
        "x-api-key": X_API_KEY,
    }
