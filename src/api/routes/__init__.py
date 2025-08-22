from .health import health_router
from .orchestration import orchestration_router
from .system import system_router

def _validate_routers():
    routers = [health_router, orchestration_router, system_router]
    for router in routers:
        if not hasattr(router, 'routes') or len(router.routes) == 0:
            raise RuntimeError(f"Router {router} has no routes configured")

try:
    _validate_routers()
except Exception as e:
    import logging
    logging.error(f"Router validation failed: {e}")

__all__ = [
    "health_router",
    "orchestration_router",
    "system_router"
]