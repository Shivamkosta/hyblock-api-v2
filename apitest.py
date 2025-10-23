# import asyncio
# import aiohttp
# import time
# from asyncio import Semaphore
# BURST_LIMIT = 10
# TOTAL_REQUESTS = 10
# async def fetch(session, url, sem):
#     async with sem:  # limit concurrent requests
#         async with session.get(url) as resp:
#             return await resp.text()
# async def main():
#     sem = Semaphore(BURST_LIMIT)
#     urls = ["https://api.dev.hyblockcapital.com/v2/"] * TOTAL_REQUESTS
#     start = time.time()
#     async with aiohttp.ClientSession() as session:
#         tasks = [fetch(session, u, sem) for u in urls]
#         results = await asyncio.gather(*tasks)
#     print(f"Took {time.time() - start:.2f}s for {TOTAL_REQUESTS} requests")
# asyncio.run(main())

import asyncio
import aiohttp
import time
CLIENT_ID = "6kvi55ad6atev71r16456o9b3t"
CLIENT_SECRET = "1btgrcr4aemr737iebr5qfbkeqt660dtc1oalmr0gunsduqppgbq"
API_KEY = "wLuSQVTZOR9iEml5eRZiu5ByFBC7kfRc1DfZv9IA"
GRANT_TYPE = "client_credentials"
AUTH_URL = "https://auth-api.hyblockcapital.com/oauth2/token"
BASE_URL = "https://api.hyblockcapital.com/v2"
ORDERBOOK_PATH = "/bidAsk"

BURST_LIMIT = 10
TOTAL_REQUESTS = 10
QUERY = {
    "timeframe": "1m",
    "coin": "BTC",
    "exchange": "binance_perp_stable",
    "limit": 5
}
async def update_access_token(session):
    auth_data = {
        "grant_type": GRANT_TYPE,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
    }
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    async with session.post(AUTH_URL, data=auth_data, headers=headers) as resp:
        resp_json = await resp.json()
        if "access_token" not in resp_json:
            raise Exception(f"Token error: {resp_json}")
        return resp_json["access_token"]

async def get_data(session, path, base_url, query_params, token, sem, idx):
    async with sem:
        headers = {
            "Authorization": f"Bearer {token}",
            "x-api-key": API_KEY
        }
        url = base_url + path
        try:
            async with session.get(url, params=query_params, headers=headers) as resp:
                result = await resp.json()
                print(f"[{idx}] Status: {resp.status}")
                return result
        except Exception as e:
            print(f"[{idx}] Request failed: {e}")
            return None

async def main():
    sem = asyncio.Semaphore(BURST_LIMIT)
    async with aiohttp.ClientSession() as session:
        token = await update_access_token(session)
        start_time = time.time()
        tasks = [
            get_data(session, ORDERBOOK_PATH, BASE_URL, QUERY, token, sem, i)
            for i in range(TOTAL_REQUESTS)
        ]
        results = await asyncio.gather(*tasks)
        duration = time.time() - start_time
        print(f"\n:white_check_mark: Completed {TOTAL_REQUESTS} requests in {duration:.2f} seconds")
        return results

if __name__ == "__main__":
    asyncio.run(main())