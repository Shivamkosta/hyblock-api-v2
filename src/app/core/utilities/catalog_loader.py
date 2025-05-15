from src.app.core.database import get_collection_instance
from src.app.core.enums import Dbs


class CatalogLoader:
    """Singleton class to load and cache exchange & coin data for different request types."""

    _instance = None
    exchange_info_store: dict = {}
    cache: dict[str, dict[str, set[str]]] = {}  # { "klines": {"binance": {'btc', 'eth', ....}} }

    # cache_members = []
    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, exchange_info_store: dict):
        if not hasattr(self, "exchange_info"):  # Prevent re-initialization
            self.cache_members = set()
            self.cache_users = set()
            self.cache_endpoint_name = []
            self.exchange_info_store = exchange_info_store

    async def wbtc_members_list(self):
        """Fetch and cache the WBTC members list asynchronously."""
        collection = await get_collection_instance("WBTC", "members")
        cursor = collection.find({}, {"name": 1, "_id": 0}).sort("name", 1)

        # Fetch all documents in a single operation instead of looping
        data = await cursor.to_list(length=None)  # PERF402 optimized

        # Process the retrieved data
        members_data = ["all"] + [item["name"] for item in data if item.get("name") != "Unknown"]

        self.cache_members = list(set(members_data))  # Remove duplicates
        return self.cache_members

    async def endpoint_name_list(self):
        collection = await get_collection_instance("SETTINGS", "professional_apis")
        cursor = collection.aggregate([{"$project": {"_id": 0, "endpoint_name": "$_id"}}])
        data = await cursor.to_list(length=None)
        self.cache_endpoint_name = [endpoint.get("endpoint_name") for endpoint in data]
        return self.cache_endpoint_name

    async def leaderboard_users_list(self):
        collection = await get_collection_instance("BITMEX", "leaderboard_notional")
        cursor = collection.aggregate(
            [
                {
                    "$unwind": {
                        "path": "$board",
                        "preserveNullAndEmptyArrays": True,
                    },
                },
                {
                    "$project": {
                        "_id": 0,
                        "name": "$board.name",
                        "profit": "$board.profit",
                        "timestamp": 1,
                    },
                },
                {
                    "$group": {
                        "_id": "$name",
                        "totalProfit": {"$sum": "$profit"},
                    },
                },
                {
                    "$sort": {
                        "totalProfit": -1,
                    },
                },
                {
                    "$project": {"_id": 0, "name": "$_id"},
                },
            ]
        )
        total_users = []
        users_list = set()
        while await cursor.fetch_next:
            document = cursor.next_object()
            total_users.append(document)
            # self.cache_users = list(set(document))
        for user in total_users:
            name = user.get("name")
            users_list.add(name)
        self.cache_users = users_list
        return self.cache_users

    async def load_catalog(self, request_type: str):
        """Fetch exchange and coin lists from the API and cache them efficiently."""

        if request_type in self.cache:
            return self.cache[request_type]

        db_client_coin_info = await get_collection_instance(Dbs.SETTINGS, "products_coin_list")
        await self.wbtc_members_list()
        await self.leaderboard_users_list()
        await self.endpoint_name_list()
        exchange_info = self.exchange_info_store.get(request_type)
        coin_map_key = exchange_info.get("map_key")
        db_client_coin_config = await db_client_coin_info.find_one({"_id": coin_map_key})
        supported_exchanges = list(db_client_coin_config.get("precision", {}).keys()) if coin_map_key == "oiprofile" else exchange_info.get("supported_exchange", [])
        catalog = {}

        # Populate catalog with supported exchanges
        if coin_map_key == "coin_details":
            catalog = {
                exchange.lower().replace("_", ""): {entry["baseasset"].lower() for entry in db_client_coin_config.get(exchange.lower().replace("_", ""), [])} for exchange in supported_exchanges
            }
        if coin_map_key == "oiprofile":
            catalog = {
                exchange.lower().replace("_", ""): {
                    coin.lower().replace("usdt", "").replace("usd", "") for coin in list(db_client_coin_config.get("precision", {}).get(exchange.lower().replace("_", ""), {}).keys())
                }
                for exchange in supported_exchanges
            }
        # Add limited coins data if available
        for key, value in exchange_info.get("limited_coins", {}).items():
            key_lower = key.lower().replace("_", "")

            catalog.setdefault(key_lower, set()).update(entry["baseasset"].lower() for entry in value)

        self.cache[request_type] = catalog

    @classmethod
    def get_wbtc_members(cls):
        """Return cached WBTC members list."""
        return cls._instance.cache_members if cls._instance else set()

    @classmethod
    def get_leaderboard_users(cls):
        return cls._instance.cache_users if cls._instance else set()

    @classmethod
    def get_endpoint_names(cls):
        return cls._instance.cache_endpoint_name if cls._instance else []

    @classmethod
    def get_catalog(cls, request_type: str):
        return cls.cache.get(
            request_type,
            {"binance": {"btc", "eth"}, "bitmex": {"btc", "eth"}, "bybit": {"btc", "eth"}, "okxqtrly": {"btc", "eth"}, "not_found": True},
        )
