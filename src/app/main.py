import asyncio
import logging
import os
import time
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_swagger_ui_html

from src.app.api.v2.routers import router as v2_router
from src.app.core.config import settings
from src.app.core.database1 import get_db_client, shutdown_db_client, startup_db_client
from src.app.core.enums import Database
from src.app.core.middleware.auth import AuthMiddleware
from src.app.core.middleware.burst_limiter import BurstLimitMiddleware
from src.app.core.middleware.rate_limiter import RateLimitMiddleware
from src.app.core.redis1 import shutdown_redis_client, startup_redis_client
from src.app.core.security import custom_openapi, get_custom_redoc_ui_html
from src.app.core.utilities.catalog_loader import CatalogLoader
from src.app.core.utilities.exception_helper import init_exception_handlers


@asynccontextmanager
async def lifespan(app: FastAPI):
    await startup_db_client()
    await startup_redis_client()
    db = get_db_client()
    db_client_exch_info = db[Database.SETTINGS]["professional_apis"]
    path_list = await db_client_exch_info.find({"map_key": {"$eq": "coin_details"}}).to_list(None)
    oi_path = await db_client_exch_info.find({"map_key": {"$eq": "oiprofile"}}).to_list(None)
    path_list.extend(oi_path)
    exchange_info = {path["_id"]: path for path in path_list}
    catalog_loader = CatalogLoader(exchange_info)
    catalog_loader_promise = [catalog_loader.load_catalog(db=db, request_type=path["_id"]) for path in path_list]
    await asyncio.gather(*catalog_loader_promise)
    logging.info("✅ API metadata fetched successfully.")
    yield
    await shutdown_db_client()
    await shutdown_redis_client()


desc = f"""
[Base URL: {settings.base_url}]

*Query params are case insensitive in all the APIs Endpoints.*\n
*Rate limit is 600 requests per minute and Burst limit is 10 requests.*\n
*Burst limit: Maximum of 10 concurrent requests (i.e., no more than 10 requests can be sent at the exact same time).*
"""
app = FastAPI(
    lifespan=lifespan,
    title="Hyblock API",
    description=desc,
    version="v2",
    openapi_url="/v2/openapi.json",
)


# Custom docs route with favicon
@app.get("/v2/api-explorer", include_in_schema=False)
async def custom_redoc_ui_html():
    return get_custom_redoc_ui_html(
        openapi_url="/v2/openapi.json",
        title="Hyblock API Documentation",
        redoc_favicon_url="https://hyblockcapital.com/favicon.ico",
    )


@app.get("/v2/doc", include_in_schema=False)
async def custom_swagger_ui_html():
    return get_swagger_ui_html(
        openapi_url="/v2/openapi.json",
        title="Hyblock API Documentation",
        swagger_favicon_url="https://hyblockcapital.com/favicon.ico",
    )


init_exception_handlers(app)

# Apply Authentication & Rate Limiter Middleware (excluding docs)
EXCLUDED_PATHS = {"/v2/doc", "/v2/api-explorer", "/v2/openapi.json", "/v2/ping"}
app.add_middleware(
    RateLimitMiddleware,
    limit=int(settings.rate_limit or 180000),
    window=int(settings.rate_limit_window or 60),
    excluded_paths=EXCLUDED_PATHS,
)
app.add_middleware(
    BurstLimitMiddleware,
    burst_limit=int(settings.burst_limit or 30000),
    excluded_paths=EXCLUDED_PATHS,
)
app.add_middleware(AuthMiddleware, excluded_paths=EXCLUDED_PATHS)


@app.middleware("http")
async def attach_timestamp(request: Request, call_next):
    request.state.timestamp = int(time.time() * 1000)
    return await call_next(request)


# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Attach OpenAPI Schema
app.openapi = lambda: custom_openapi(app)

# Register API Routes
app.include_router(v2_router, prefix="/v2")

if __name__ == "__main__":
    host = os.getenv("HOST", "0.0.0.0")  # Use 0.0.0.0 for Docker, override if needed  # noqa: S104
    port = int(os.getenv("PORT", "5000"))  # Allow PORT override
    reload = os.getenv("RELOAD", "false").lower() == "true"  # Disable reload in Docker

    uvicorn.run(app, host=host, port=port, reload=reload)
