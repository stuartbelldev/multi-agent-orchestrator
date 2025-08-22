from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException

from ...orchestration.orchestrator import AgentOrchestrator
from ..dependencies import get_orchestrator
from ..docs.system import SYSTEM_INFO_DOC, SYSTEM_METRICS_DOC, SYSTEM_SHUTDOWN_DOC

router = APIRouter(prefix="/system", tags=["system"])

@router.get("/info", **SYSTEM_INFO_DOC)
async def get_system_info(
    orchestrator: AgentOrchestrator = Depends(get_orchestrator)
):

    try:
        from ...core.config import config

        system_info = {
            "service_name": "Multi-Agent Orchestration System",
            "version": "1.0.0",
            "database": {
                "url": config.database.url.split("://")[0] + "://***",
                "echo": config.database.echo,
                "pool_size": config.database.pool_size,
                "max_overflow": config.database.max_overflow
            },
            "logging": {
                "level": config.logging.level,
                "format": config.logging.format
            },
            "orchestrator": {
                "max_concurrent_tasks": orchestrator.scheduler.max_concurrent_tasks,
                "registered_agents": len(orchestrator.get_registered_agents()),
                "active_graphs": len(orchestrator._execution_graphs)
            }
        }

        return system_info

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

@router.get("/metrics", **SYSTEM_METRICS_DOC)
async def get_system_metrics(
    orchestrator: AgentOrchestrator = Depends(get_orchestrator)
):

    try:
        status = await orchestrator.get_system_status()
        scheduler_status = orchestrator.scheduler.get_queue_status()

        metrics = {
            "orchestrator": {
                "running": status["orchestrator_running"],
                "uptime": "N/A"
            },
            "agents": {
                "registered_count": len(status["registered_agents"]),
                "types": status["registered_agents"]
            },
            "tasks": {
                "queued": scheduler_status["queued_tasks"],
                "running": scheduler_status["running_tasks"],
                "capacity_used": scheduler_status["capacity_used"]
            },
            "execution_graphs": {
                "active": status["active_execution_graphs"]
            },
            "database": {
                "connected": True
            }
        }

        return metrics

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

@router.post("/shutdown", **SYSTEM_SHUTDOWN_DOC)
async def shutdown_system(
    orchestrator: AgentOrchestrator = Depends(get_orchestrator)
):

    try:
        await orchestrator.stop()
        return {"message": "System shutdown initiated"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

system_router = router