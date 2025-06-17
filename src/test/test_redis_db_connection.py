import pytest

from src.app.core.database import get_collection_instance
from src.app.core.enums import Database
from src.app.core.redis import auth_redis


@pytest.mark.asyncio
async def test_redis_connection():
    try:
        redis_client = await auth_redis()
        response = await redis_client.ping()
        assert response is True or response == b"PONG"
    except Exception as e:
        pytest.fail(f"An error occurred while pinging Redis: {e}")


@pytest.mark.asyncio
async def test_db_connection():
    try:
        collection = await get_collection_instance(Database.ANALYTICS_DATA.value, "trade")
        data_cursor = collection.find().limit(1)
        data_list = await data_cursor.to_list(length=1)
        assert isinstance(data_list, list)
    except Exception as e:
        pytest.fail(f"An error occurred in Database Connection: {e}")
