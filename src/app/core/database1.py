from motor.motor_asyncio import AsyncIOMotorClient

from src.app.core.config import settings


class DBManager:
    """A singleton class to manage the database client."""

    client: AsyncIOMotorClient | None = None


db_manager = DBManager()


async def startup_db_client():
    """Create the database client on startup."""
    if db_manager.client is None:
        db_manager.client = AsyncIOMotorClient(settings.mongo_uri, maxPoolSize=500, connect=False)


async def shutdown_db_client():
    """Close the database client on shutdown."""
    if db_manager.client:
        db_manager.client.close()
        db_manager.client = None


def get_db_client() -> AsyncIOMotorClient:
    """Dependency to get the database instance."""
    if db_manager.client is None:
        raise Exception("Database client not initialized. Make sure to run startup event.")
    return db_manager.client
