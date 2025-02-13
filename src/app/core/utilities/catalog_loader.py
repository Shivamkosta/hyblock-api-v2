import httpx
import time
from typing import Dict, Set

class CatalogLoader:
    """Singleton class to load and cache exchange & coin data for different request types."""
    _instance = None
    cache: Dict[str, Dict[str, Set[str]]] = {}  # { "klines": {"exchanges": {...}, "coins": {...}}, "volume": {...} }
    last_updated: Dict[str, float] = {}  # Tracks last fetch time for each request type
    cache_ttl = 3600  # 1 hour TTL

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(CatalogLoader, cls).__new__(cls)
        return cls._instance

    async def load_catalog(self, request_type: str):
        """Fetch exchange and coin lists from the API and cache them."""
        if request_type in self.cache:
            return  # Use cached data if within TTL

        url = f"https://api.example.com/catalog/{request_type}"
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url)
                data = response.json()
                self.cache[request_type] = {
                    "exchanges": set(data["exchanges"]),
                    "coins": set(data["coins"]),
                }
                self.last_updated[request_type] = time.time()
            except Exception as e:
                print(f"Failed to fetch catalog for {request_type}: {e}")

    async def validate_exchange(self, request_type: str, exchange: str):
        """Validate if the given exchange is valid for the request type."""
        if request_type not in self.cache:
            await self.load_catalog(request_type)  # Lazy load if not already cached
        return exchange in self.cache.get(request_type, {}).get("exchanges", {})

    async def validate_coin(self, request_type: str, coin: str):
        """Validate if the given coin is valid for the request type."""
        if request_type not in self.cache:
            await self.load_catalog(request_type)  # Lazy load if not already cached
        return coin in self.cache.get(request_type, {}).get("coins", {})