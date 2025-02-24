import asyncio
import logging

from motor.motor_asyncio import AsyncIOMotorClient

from src.app.core.config import settings

# Global cached MongoDB client
cached_db_client = None
mongo_lock = asyncio.Lock()  # Lock to prevent race conditions


async def get_mongo_client():
    """
    Establish a connection to MongoDB and cache the client.
    Uses an async lock to prevent multiple connection attempts.
    """
    global cached_db_client
    async with mongo_lock:
        if not cached_db_client:
            try:
                mongo_url = (
                    f"mongodb+srv://{settings.mongo_user_name}:{settings.mongo_password}@"
                    f"{settings.mongo_domain}/?retryWrites=true&w=majority"
                )
                cached_db_client = AsyncIOMotorClient(mongo_url)
                logging.info("✅ MongoDB connection established successfully.")
            except Exception as e:
                logging.error(f"❌ Error: Unable to connect to MongoDB: {e}")
                cached_db_client = None
        return cached_db_client


async def get_collection_instance(db_name: str, collection_name: str):
    """
    Retrieve a specific collection instance from MongoDB.
    Returns None if the connection fails.
    """
    client = await get_mongo_client()
    if client:
        return client[db_name][collection_name]
    logging.error(f"❌ Error: Failed to get collection {db_name}.{collection_name}")
    return None
