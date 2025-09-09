import asyncio
import logging
import os
import time
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_swagger_ui_html

from src.app.api.v2.routers import router as v2_router
from src.app.core.config import settings
from src.app.core.database1 import get_db_client, shutdown_db_client, startup_db_client
from src.app.core.enums import Database
from src.app.core.middleware.auth import AuthMiddleware
from src.app.core.middleware.burst_limiter import BurstLimitMiddleware
from src.app.core.middleware.rate_limiter import RateLimitMiddleware
from src.app.core.redis1 import shutdown_auth_redis_client, shutdown_redis_client, startup_redis_client
from src.app.core.security import custom_openapi, get_custom_redoc_ui_html
from src.app.core.utilities.catalog_loader import CatalogLoader
from src.app.core.utilities.exception_helper import ErrorCode, raise_http_exception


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
    await shutdown_auth_redis_client()


desc = f"""
[Base URL: {settings.base_url}]

*Query params are case insensitive in all the APIs Endpoints.*\n
*Rate limit is 600 requests per minute and Burst limit is 10 requests.*
"""
app = FastAPI(
    lifespan=lifespan,
    title="Professional API",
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


@app.middleware("http")
async def attach_timestamp(request: Request, call_next):
    request.state.timestamp = int(time.time() * 1000)  # Attach timestamp to request object
    return await call_next(request)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    detail = ""
    status_code = 422
    ERROR_CODE: ErrorCode = "INVALID_INPUT"
    for err in exc.errors():
        if err["type"] == "missing":
            ERROR_CODE = "BAD_REQUEST"
            status_code = 400
            detail += f"{err['loc'][1]} is missing, "
        elif err["type"] == "enum":
            detail += f"{err['loc'][1]} must be in {err['ctx']['expected']}"
        else:
            detail += f"Invalid {err['loc'][1]}, "
    raise_http_exception(status_code=status_code, error_code=ERROR_CODE, message=detail.strip(", "))


# Apply Authentication & Rate Limiter Middleware (excluding docs)
EXCLUDED_PATHS = {"/v2/doc", "/v2/api-explorer", "/v2/openapi.json", "/v2/ping"}

app.add_middleware(
    RateLimitMiddleware,
    limit=int(settings.rate_limit or 600),
    window=int(settings.rate_limit_window or 60),
    excluded_paths=EXCLUDED_PATHS,
)
app.add_middleware(
    BurstLimitMiddleware,
    burst_limit=int(settings.burst_limit or 10),
    excluded_paths=EXCLUDED_PATHS,
)
app.add_middleware(AuthMiddleware, excluded_paths=EXCLUDED_PATHS)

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
