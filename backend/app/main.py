from contextlib import asynccontextmanager
import logging
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.api.v1.api import api_router
from app.api.v1 import redirects
from app.config.settings import settings
from app.database.redis import redis_manager

# Configure logging format and level
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manages the startup and shutdown lifecycles of external resource connections."""
    # Run on startup
    await redis_manager.connect()
    yield
    # Run on shutdown
    await redis_manager.disconnect()


app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="Production-ready highly scalable URL Shortener platform",
    lifespan=lifespan,
)

# Set CORS origins wildcard/lists for web client
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Routers
# API endpoints route (/api/v1)
app.include_router(api_router, prefix=settings.API_V1_STR)
# Redirection router (/r)
app.include_router(redirects.router, prefix="/r")


@app.get("/")
async def root() -> dict:
    """Home root metadata query."""
    return {
        "name": settings.PROJECT_NAME,
        "description": "LinkLite Scalable URL Shortener API service.",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Catches all unhandled server exceptions to format into uniform production logs and error payloads."""
    logger.exception(f"Unhandled server error occurred: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An internal server error occurred. Please contact system support."}
    )
