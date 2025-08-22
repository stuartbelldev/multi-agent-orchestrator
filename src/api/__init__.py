import os

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from ..core.logging import get_logger
from .routes import health_router, orchestration_router, system_router

logger = get_logger(__name__)


async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    debug_mode = os.getenv("DEBUG", "false").lower() == "true"
    logger.error(f"Unhandled error in {request.url}: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc) if debug_mode else "An error occurred"
        }
    )


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    logger.warning(f"HTTP {exc.status_code} error in {request.url}: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail}
    )


def create_app(lifespan=None) -> FastAPI:
    debug_mode = os.getenv("DEBUG", "false").lower() == "true"
    cors_origins = os.getenv("CORS_ORIGINS", "*").split(",")

    app = FastAPI(
        title="Multi-Agent Orchestration System",
        description="Advanced AI orchestration platform with execution graphs and agent coordination",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        debug=debug_mode,
        lifespan=lifespan,
        swagger_ui_oauth2_redirect_url=None
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )

    app.exception_handler(Exception)(global_exception_handler)
    app.exception_handler(HTTPException)(http_exception_handler)

    try:
        app.include_router(health_router)
        app.include_router(orchestration_router, tags=["Orchestration"])
        app.include_router(system_router, tags=["System"])
        logger.info("Successfully registered API routes")
    except Exception as e:
        logger.error(f"Failed to register routes: {e}")
        raise

    return app

__all__ = [
    "create_app",
    "global_exception_handler",
    "http_exception_handler"
]