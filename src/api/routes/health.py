from datetime import datetime
from typing import Any, Dict

from fastapi import APIRouter

from ...core.logging import get_logger
from ..docs.health import ROOT_DOC, HEALTH_CHECK_DOC

logger = get_logger(__name__)

router = APIRouter(tags=["Health"])


@router.get("/", **ROOT_DOC)
async def root() -> Dict[str, Any]:
    return {
        "service": "Multi-Agent Orchestration System",
        "version": "1.0.0",
        "status": "online",
        "documentation": {
            "interactive_docs": "/docs",
            "alternative_docs": "/redoc",
            "openapi_spec": "/openapi.json"
        },
        "api_endpoints": {
            "health": "/health",
            "system": "/system",
            "orchestration": "/orchestration"
        },
        "description": "Advanced AI orchestration platform with execution graphs and agent coordination"
    }


@router.get("/health", **HEALTH_CHECK_DOC)
async def health() -> Dict[str, Any]:
    try:
        return {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "components": {
                "api": "healthy",
                "database": "healthy",
                "orchestrator": "healthy"
            }
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e)
        }


health_router = router
