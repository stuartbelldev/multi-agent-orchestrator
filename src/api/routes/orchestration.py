from datetime import timedelta
from typing import Any, Dict
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from ...core.exceptions import OrchestrationError
from ...models.schemas import (CreateTaskRequest, ExecutionGraphRequest,
                               ExecutionGraphResponse, SystemStatusResponse,
                               TaskResponse)
from ...orchestration.orchestrator import AgentOrchestrator
from ..dependencies import get_orchestrator
from ..docs.orchestration import (
    SUBMIT_TASK_DOC, EXECUTION_GRAPH_DOC, TASK_STATUS_DOC, EXECUTION_GRAPH_STATUS_DOC,
    CANCEL_TASK_DOC, CANCEL_EXECUTION_GRAPH_DOC, SYSTEM_STATUS_DOC, LIST_AGENTS_DOC,
    LIST_PENDING_TASKS_DOC, LIST_EXECUTION_GRAPHS_DOC
)

router = APIRouter(prefix="/orchestration", tags=["orchestration"])

@router.post(
    "/submit",
    response_model=TaskResponse,
    **SUBMIT_TASK_DOC
)
async def submit_task(
    task_request: CreateTaskRequest,
    orchestrator: AgentOrchestrator = Depends(get_orchestrator)
) -> TaskResponse:
    try:
        from ...models.domain import TaskDefinition

        task = TaskDefinition(
            task_name=task_request.task_name,
            agent_type=task_request.agent_type,
            task_params=task_request.task_params,
            priority=task_request.priority,
            timeout=task_request.timeout
        )

        delay = None
        if task_request.delay_seconds:
            delay = timedelta(seconds=task_request.delay_seconds)

        task_id = await orchestrator.submit_task(task, delay)

        return TaskResponse(
            task_id=str(task_id),
            status="submitted",
            message=f"Task {task.task_name} submitted successfully"
        )

    except OrchestrationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


@router.post(
    "/execution-graphs",
    response_model=ExecutionGraphResponse,
    **EXECUTION_GRAPH_DOC
)
async def submit_execution_graph(
    graph_request: ExecutionGraphRequest,
    orchestrator: AgentOrchestrator = Depends(get_orchestrator)
):

    try:
        from ...models.domain import TaskDefinition

        tasks = []
        for task_req in graph_request.tasks:
            task = TaskDefinition(
                task_name=task_req.task_name,
                agent_type=task_req.agent_type,
                task_params=task_req.task_params,
                priority=task_req.priority,
                timeout=task_req.timeout
            )
            tasks.append(task)

        graph_id = await orchestrator.submit_execution_graph(
            tasks, 
            graph_request.dependencies
        )

        return ExecutionGraphResponse(
            graph_id=str(graph_id),
            status="submitted",
            message=f"Execution graph with {len(tasks)} tasks submitted successfully",
            task_count=len(tasks)
        )

    except OrchestrationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

@router.get(
    "/tasks/{task_id}",
    response_model=Dict[str, Any],
    **TASK_STATUS_DOC
)
async def get_task_status(
    task_id: UUID,
    orchestrator: AgentOrchestrator = Depends(get_orchestrator)
):

    try:
        task_status = await orchestrator.get_task_status(task_id)
        if not task_status:
            raise HTTPException(status_code=404, detail="Task not found")

        return task_status

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

@router.get(
    "/execution-graphs/{graph_id}",
    response_model=Dict[str, Any],
    **EXECUTION_GRAPH_STATUS_DOC
)
async def get_execution_graph_status(
    graph_id: UUID,
    orchestrator: AgentOrchestrator = Depends(get_orchestrator)
):

    try:
        graph_status = await orchestrator.get_execution_graph_status(graph_id)
        if not graph_status:
            raise HTTPException(status_code=404, detail="Execution graph not found")

        return graph_status

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

@router.delete(
    "/tasks/{task_id}",
    **CANCEL_TASK_DOC
)
async def cancel_task(
    task_id: UUID,
    orchestrator: AgentOrchestrator = Depends(get_orchestrator)
):

    try:
        success = await orchestrator.cancel_task(task_id)
        if not success:
            raise HTTPException(status_code=404, detail="Task not found or already completed")

        return {"message": f"Task {task_id} cancelled successfully"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

@router.delete(
    "/execution-graphs/{graph_id}",
    **CANCEL_EXECUTION_GRAPH_DOC
)
async def cancel_execution_graph(
    graph_id: UUID,
    orchestrator: AgentOrchestrator = Depends(get_orchestrator)
):

    try:
        success = await orchestrator.cancel_execution_graph(graph_id)
        if not success:
            raise HTTPException(status_code=404, detail="Execution graph not found")

        return {"message": f"Execution graph {graph_id} cancelled successfully"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

@router.get(
    "/system/status",
    response_model=SystemStatusResponse,
    **SYSTEM_STATUS_DOC
)
async def get_system_status(
    orchestrator: AgentOrchestrator = Depends(get_orchestrator)
):

    try:
        status = await orchestrator.get_system_status()

        return SystemStatusResponse(
            orchestrator_running=status["orchestrator_running"],
            registered_agents=status["registered_agents"],
            active_execution_graphs=status["active_execution_graphs"],
            scheduler_status=status["scheduler"],
            executor_status=status["executor"]
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

@router.get(
    "/agents",
    **LIST_AGENTS_DOC
)
async def list_registered_agents(
    orchestrator: AgentOrchestrator = Depends(get_orchestrator)
):

    try:
        agents = orchestrator.get_registered_agents()
        return {"agents": agents, "count": len(agents)}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

@router.get(
    "/tasks",
    **LIST_PENDING_TASKS_DOC
)
async def list_pending_tasks(
    limit: int = 100,
    orchestrator: AgentOrchestrator = Depends(get_orchestrator)
):

    try:
        pending_tasks = await orchestrator.scheduler.get_pending_tasks()

        limited_tasks = pending_tasks[:limit] if len(pending_tasks) > limit else pending_tasks

        return {
            "tasks": limited_tasks,
            "count": len(limited_tasks),
            "total_pending": len(pending_tasks)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

@router.get(
    "/execution-graphs",
    **LIST_EXECUTION_GRAPHS_DOC
)
async def list_execution_graphs(
    orchestrator: AgentOrchestrator = Depends(get_orchestrator)
):

    try:
        active_graphs = []
        for graph_id in orchestrator._execution_graphs.keys():
            graph_status = await orchestrator.get_execution_graph_status(graph_id)
            if graph_status:
                active_graphs.append({
                    "graph_id": str(graph_id),
                    "total_nodes": graph_status["total_nodes"],
                    "completed_nodes": graph_status["completed_nodes"],
                    "is_complete": graph_status["is_complete"]
                })

        return {
            "execution_graphs": active_graphs,
            "count": len(active_graphs)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

orchestration_router = router