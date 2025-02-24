from typing import Dict, Set

from src.app.core.database import get_collection_instance
from src.app.core.enums import Dbs


class CatalogLoader:
    """Singleton class to load and cache exchange & coin data for different request types."""

    _instance = None
    exchange_info_store: dict = {}
    cache: Dict[
        str, Dict[str, Set[str]]
    ] = {}  # { "klines": {"binance": {'btc', 'eth', ....}} }

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, exchange_info_store: dict):
        if not hasattr(self, "exchange_info"):  # Prevent re-initialization
            self.exchange_info_store = exchange_info_store

    async def load_catalog(self, request_type: str):
        """Fetch exchange and coin lists from the API and cache them efficiently."""
        if request_type in self.cache:
            return self.cache[request_type]

        db_client_coin_info = await get_collection_instance(
            Dbs.SETTINGS, "products_coin_list"
        )
        exchange_info = self.exchange_info_store.get(request_type)

        coin_map_key = exchange_info.get("map_key")

        db_client_coin_config = await db_client_coin_info.find_one(
            {"_id": coin_map_key}
        )

        supported_exchanges = exchange_info.get("supported_exchange", [])
        catalog = {}

        # Populate catalog with supported exchanges
        if coin_map_key == "coin_details":
            catalog = {
                exchange.lower().replace("_", ""): {
                    entry["baseasset"].lower()
                    for entry in db_client_coin_config.get(
                        exchange.lower().replace("_", ""), []
                    )
                }
                for exchange in supported_exchanges
            }
        # Add limited coins data if available
        for key, value in exchange_info.get("limited_coins", {}).items():
            key_lower = key.lower().replace("_", "")

            catalog.setdefault(key_lower, set()).update(
                entry["baseasset"].lower() for entry in value
            )

        self.cache[request_type] = catalog

    @classmethod
    def get_catalog(cls, request_type: str):
        return cls.cache.get(
            request_type,
            {
                "binance": {"btc", "eth"},
                "bitmex": {"btc", "eth"},
                "bybit": {"btc", "eth"},
            },
        )
