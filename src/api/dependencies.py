from fastapi import Request

from ..orchestration.orchestrator import AgentOrchestrator


async def get_orchestrator(request: Request) -> AgentOrchestrator:
    return request.app.state.orchestrator


__all__ = ["get_orchestrator"]
