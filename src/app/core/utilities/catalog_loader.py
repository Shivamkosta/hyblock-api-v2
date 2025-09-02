import asyncio

from motor.motor_asyncio import AsyncIOMotorClient

from src.app.core.database1 import get_db_client
from src.app.core.enums import Database


class CatalogLoader:
    """Singleton class to load and cache exchange & coin data for different request types."""

    _instance = None
    exchange_info_store: dict = {}
    cache: dict[str, dict[str, set[str]]] = {}  # { "klines": {"binancestable": {'btc', 'eth', ....}} }

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, exchange_info_store: dict):
        # Ensure initialization logic runs only once for the singleton instance
        if not hasattr(self, "_initialization_started"):
            self._initialization_started = True

            self.cache_members = set()
            self.cache_coin_symbol_map = {}
            self.cache_users = set()
            self.cache_trollbox_users = set()
            self.cache_endpoint_name = []  # Initialized as list in original code
            self.exchange_info_store = exchange_info_store
            self.cache_coin_config = {}

            self._initial_load_event = asyncio.Event()

            loop = asyncio.get_running_loop()
            loop.create_task(self._perform_initial_async_loads())

    async def _perform_initial_async_loads(self):
        """Performs the initial asynchronous data loading."""
        try:
            # Gather all initial loading tasks to run them concurrently
            await asyncio.gather(
                self.coin_config(),
                self.wbtc_members_list(),
                self.leaderboard_users_list(),
                self.endpoint_name_list(),
                self.trollbox_users_list(),  # Included as it fits the pattern of initial cache loading
            )
        except Exception as e:
            raise RuntimeError("CatalogLoader must be instantiated within a running asyncio event loop.") from e
        finally:
            self._initial_load_event.set()  # Signal that the initial loading attempt is complete

    async def ensure_initial_data_loaded(self):
        """Waits for the initial asynchronous data loading tasks to complete."""
        if hasattr(self, "_initial_load_event"):
            await self._initial_load_event.wait()

    async def coin_config(self):
        """Fetch and cache coin config for coin_details and oi_profile asynchronously."""
        db = get_db_client()
        collection = db[Database.SETTINGS.value]["products_coin_list"]
        cursor = collection.aggregate(
            [{"$match": {"$or": [{"_id": "coin_details"}, {"_id": "oiprofile"}]}}]
        )
        data = await cursor.to_list(length=None)
        coin_data = {item["_id"]: item for item in data}
        self.cache_coin_config = coin_data
        return self.cache_coin_config

    async def wbtc_members_list(self):
        """Fetch and cache the WBTC members list asynchronously."""
        db = get_db_client()
        collection = db["WBTC"]["members"]
        cursor = collection.aggregate(
            [
                {"$group": {"_id": "$name"}},
                {"$project": {"name": "$_id", "_id": 0}},
                {"$match": {"name": {"$ne": "Unknown"}}},
                {"$sort": {"name": 1}},
            ]
        )
        data = await cursor.to_list(length=None)  # PERF402 optimized
        members_data = ["all"] + [item["name"] for item in data if item.get("name") != "Unknown"]
        self.cache_members = list(set(members_data))
        return self.cache_members

    async def endpoint_name_list(self):
        db = get_db_client()
        collection = db["SETTINGS"]["professional_apis"]
        cursor = collection.aggregate([{"$project": {"_id": 0, "endpoint_name": "$_id"}}])
        data = await cursor.to_list(length=None)
        self.cache_endpoint_name = [endpoint.get("endpoint_name") for endpoint in data]
        return self.cache_endpoint_name

    async def trollbox_users_list(self):
        db = get_db_client()
        collection = db["BITMEX"]["troll_box_raw"]
        cursor = collection.aggregate(
            [
                {"$group": {"_id": "$user", "positions": {"$sum": 1}, "sizeSum": {"$sum": "$size"}}},
                {"$match": {"positions": {"$gte": 2}, "sizeSum": {"$gte": 1000000}}},
                {"$project": {"_id": 0, "name": "$_id", "post": "$pos"}},
            ]
        )
        users_list = set()
        # Simplified loop based on common async library patterns (e.g., motor)
        async for document in cursor:  # Assumes cursor is an async iterator
            name = document.get("name")
            if name:
                users_list.add(name)
        self.cache_trollbox_users = users_list
        return self.cache_trollbox_users

    async def leaderboard_users_list(self):
        db = get_db_client()
        collection = db["ANALYTICS_DATA"]["leaderboard"]
        cursor = collection.aggregate(
            [{"$unwind": "$b"}, {"$project": {"_id": 0, "username": {"$arrayElemAt": ["$b", 2]}}}, {"$group": {"_id": None, "name": {"$addToSet": "$username"}}}, {"$project": {"_id": 0, "name": 1}}]
        )

        users_list = set()
        async for document in cursor:
            name_list = document.get("name", [])
            users_list.update(name_list)
        self.cache_users = users_list
        return self.cache_users

    async def load_catalog(self, request_type: str, db: AsyncIOMotorClient):
        """Fetch exchange and coin lists from the API and cache them efficiently."""
        # Ensure initial caches (members, users, endpoints) are loaded
        await self.ensure_initial_data_loaded()

        if request_type in self.cache:
            return self.cache[request_type]

        # The initial loads of wbtc_members_list, leaderboard_users_list, endpoint_name_list
        # are now handled by _perform_initial_async_loads, triggered from __init__.
        # No need to call them directly here again unless this method is also for refreshing them.
        db_client_coin_info = db[Database.SETTINGS.value]["products_coin_list"]
        exchange_info = self.exchange_info_store.get(request_type)

        if not exchange_info:
            self.cache[request_type] = {}  # Cache an empty dict for this unknown request_type
            return {}

        coin_map_key = exchange_info.get("map_key")
        db_client_coin_config = self.cache_coin_config.get(coin_map_key)
        if not db_client_coin_config:
            db_client_coin_config = await db_client_coin_info.find_one({"_id": coin_map_key})
            self.cache_coin_config[coin_map_key] = db_client_coin_config

        if not db_client_coin_config:
            self.cache[request_type] = {}
            return {}

        supported_exchanges = list(db_client_coin_config.get("precision", {}).keys()) if coin_map_key == "oiprofile" else exchange_info.get("supported_exchange", [])
        catalog = {}
        if coin_map_key == "coin_details":
            for exchange in supported_exchanges:
                exchange_key_in_config = exchange.lower().replace("_", "")
                assets_data = db_client_coin_config.get(exchange_key_in_config, [])
                catalog[exchange_key_in_config] = set()
                self.cache_coin_symbol_map[exchange_key_in_config] = {}

                for entry in assets_data:
                    if isinstance(entry, dict) and "baseasset" in entry and entry.get("mainchartlisting", "true"):
                        baseasset = entry["baseasset"].lower()
                        catalog[exchange_key_in_config].add(baseasset)
                        self.cache_coin_symbol_map[exchange_key_in_config][baseasset] = entry.get("name", "").lower()
                        
        elif coin_map_key == "oiprofile":
            for exchange in supported_exchanges:
                exchange_key_in_config = exchange.lower().replace("_", "")
                coins_data = db_client_coin_config.get("precision", {}).get(exchange_key_in_config, {})
                catalog[exchange_key_in_config] = {coin.lower().replace("usdt", "").replace("usd", "") for coin in coins_data}

        for key, value in exchange_info.get("limited_coins", {}).items():
            key_lower = key.lower().replace("_", "")
            current_assets = catalog.setdefault(key_lower, set())
            if isinstance(value, list):
                for entry in value:
                    if isinstance(entry, dict) and "baseasset" in entry:
                        current_assets.add(entry["baseasset"].lower())

        self.cache[request_type] = catalog
        return catalog

    @classmethod
    def get_wbtc_members(cls):
        """Return cached WBTC members list."""
        return cls._instance.cache_members if cls._instance and hasattr(cls._instance, "cache_members") else set()

    @classmethod
    def get_coin_symbol_map(cls):
        """Return cached coin symbol map."""
        return cls._instance.cache_coin_symbol_map if cls._instance and hasattr(cls._instance, "cache_coin_symbol_map") else {}

    @classmethod
    def get_trollbox_users(cls):
        return cls._instance.cache_trollbox_users if cls._instance and hasattr(cls._instance, "cache_trollbox_users") else set()

    @classmethod
    def get_leaderboard_users(cls):
        return cls._instance.cache_users if cls._instance and hasattr(cls._instance, "cache_users") else set()

    @classmethod
    def get_endpoint_names(cls):
        return cls._instance.cache_endpoint_name if cls._instance and hasattr(cls._instance, "cache_endpoint_name") else []

    @classmethod
    def get_coin_precision(cls, exchange: str, coin: str, request_type: str):
        key = f"{exchange.lower()}_precision"
        if cls._instance and request_type in cls.cache:
            exchange_data = cls.cache[request_type].get(key)
            if isinstance(exchange_data, dict):
                return exchange_data.get(coin.lower(), "100")  # default to 100 if coin not found
        return "100"  # default fallback

    @classmethod
    def get_catalog(cls, request_type: str):
        # Provide a more robust default if _instance isn't fully set up or request_type is missing
        if cls._instance and request_type in cls.cache:
            return cls.cache[request_type]
        return {
            "binance": {"btc", "eth", "alt", "aave", "aevo"},
            "bitmex": {"btc", "eth"},
            "bybit": {"btc", "eth"},
            "okxqtrly": {"btc", "eth"},
            "okx": {"btc", "eth"},
            "binancespot": {"btc", "eth"},
            "binancecoinmargin": {"btc", "eth"},
            "huobi": {"btc", "eth"},
            "bitfinex": {"btc", "eth"},
            "deribit": {"btc", "eth"},
            "arkham": {"btc", "eth"},
            "arkhamspot": {"btc", "eth"},
            "coinbase": {"btc", "eth"},
            "gemini": {"btc", "eth"},
            "phemex": {"btc", "eth"},
            "not_found": True,
        }
