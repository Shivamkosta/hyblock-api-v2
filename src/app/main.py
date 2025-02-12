import uvicorn
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from jwt import InvalidTokenError
from starlette.responses import JSONResponse

from src.app.api.v2.routers import router as v2_router
from src.app.core.middleware.auth import AuthMiddleware

# Initialize the FastAPI app
app = FastAPI(
    title="Professional API",
    description="A professional FastAPI application with versioning.",
    version="2.0.0",
    docs_url="/doc",
    redoc_url="/api-explorer",
    swagger_ui_parameters={"swagger_ui_init_oauth": {"clientId": "my-client-id"}},
    openapi_url="/openapi.json",
    swagger_favicon_url="https://hyblockcapital.com/favicon.ico"
)

# Add authentication middleware
app.add_middleware(AuthMiddleware)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include versioned routers
app.include_router(v2_router, prefix="/v2")

# Root endpoint
@app.get("/")
def read_root():
    return {"message": "Welcome to the Professional API!"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
