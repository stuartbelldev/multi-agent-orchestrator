from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from .domain import TaskStatus


class CreateTaskRequest(BaseModel):

    task_name: str = Field(..., description="Name of the task", example="analyze_data")
    agent_type: str = Field(..., description="Type of agent to execute the task", example="data_fetcher")
    task_params: Dict[str, Any] = Field(
        default_factory=dict, 
        description="Task parameters",
        example={"url": "https://api.example.com/data", "format": "json"}
    )
    priority: int = Field(default=5, ge=1, le=10, description="Task priority (1-10)", example=7)
    timeout: Optional[int] = Field(default=300, description="Task timeout in seconds", example=300)
    delay_seconds: Optional[int] = Field(default=None, description="Delay before execution in seconds", example=10)

class TaskDetailResponse(BaseModel):

    task_id: str = Field(example="123e4567-e89b-12d3-a456-426614174000")
    task_name: str = Field(example="analyze_data")
    agent_type: str = Field(example="data_fetcher")
    status: TaskStatus = Field(example="completed")
    priority: int = Field(example=7)
    result: Optional[Dict[str, Any]] = Field(
        default=None,
        example={"data_count": 150, "processed": True, "output_file": "analysis_result.json"}
    )
    error_message: Optional[str] = Field(default=None, example=None)
    created_at: datetime = Field(example="2025-08-22T10:30:00Z")
    started_at: Optional[datetime] = Field(default=None, example="2025-08-22T10:30:05Z")
    completed_at: Optional[datetime] = Field(default=None, example="2025-08-22T10:32:15Z")

class TaskResponse(BaseModel):

    task_id: str = Field(..., description="Task identifier", example="123e4567-e89b-12d3-a456-426614174000")
    status: str = Field(..., description="Task status", example="submitted")
    message: str = Field(..., description="Status message", example="Task analyze_data submitted successfully")

class TaskStatusResponse(BaseModel):

    task_id: str = Field(example="123e4567-e89b-12d3-a456-426614174000")
    status: TaskStatus = Field(example="running")
    message: Optional[str] = Field(default=None, example="Task is currently being processed")

class SystemStatsResponse(BaseModel):

    queue_size: int = Field(example=8)
    agents: Dict[str, Dict[str, int]] = Field(
        example={
            "data_fetcher": {"active": 2, "idle": 1},
            "text_processor": {"active": 1, "idle": 2},
            "chart_generator": {"active": 0, "idle": 1}
        }
    )
    workers: int = Field(example=6)
    running: bool = Field(example=True)
    available_agent_types: List[str] = Field(
        example=["data_fetcher", "text_processor", "chart_generator"]
    )
    timestamp: datetime = Field(example="2025-08-22T10:30:00Z")

class HealthCheckResponse(BaseModel):

    status: str = Field(example="healthy")
    version: str = Field(example="1.0.0")
    timestamp: datetime = Field(example="2025-08-22T10:30:00Z")
    database_connected: bool = Field(example=True)
    agents_available: int = Field(example=3)
    active_tasks: int = Field(example=5)

class ErrorResponse(BaseModel):

    error: str = Field(example="ValidationError")
    message: str = Field(example="Invalid task parameters provided")
    details: Optional[Dict[str, Any]] = Field(
        default=None,
        example={"field": "agent_type", "issue": "Agent type 'invalid_agent' not found"}
    )
    timestamp: datetime = Field(default_factory=datetime.utcnow, example="2025-08-22T10:30:00Z")

class ExecutionGraphRequest(BaseModel):

    tasks: List[CreateTaskRequest] = Field(
        ..., 
        description="List of tasks in the graph",
        example=[
            {
                "task_name": "fetch_data",
                "agent_type": "data_fetcher",
                "task_params": {"url": "https://api.example.com/data"},
                "priority": 8
            },
            {
                "task_name": "process_data",
                "agent_type": "text_processor",
                "task_params": {"input_source": "fetch_data_output"},
                "priority": 5
            },
            {
                "task_name": "create_chart",
                "agent_type": "chart_generator",
                "task_params": {"data_source": "process_data_output", "chart_type": "bar"},
                "priority": 3
            }
        ]
    )
    dependencies: Optional[Dict[str, List[str]]] = Field(
        default=None, 
        description="Dependencies mapping task names to their dependency task names",
        example={
            "process_data": ["fetch_data"],
            "create_chart": ["process_data"]
        }
    )

class ExecutionGraphResponse(BaseModel):

    graph_id: str = Field(
        ..., 
        description="Unique identifier for the execution graph",
        example="456e7890-e89b-12d3-a456-426614174001"
    )
    status: str = Field(..., description="Status of the graph submission", example="submitted")
    message: str = Field(
        ..., 
        description="Status message",
        example="Execution graph with 3 tasks submitted successfully"
    )
    task_count: int = Field(..., description="Number of tasks in the graph", example=3)

class SystemStatusResponse(BaseModel):

    orchestrator_running: bool = Field(
        ..., 
        description="Whether orchestrator is running",
        example=True
    )
    registered_agents: List[str] = Field(
        ..., 
        description="List of registered agent types",
        example=["data_fetcher", "text_processor", "chart_generator"]
    )
    active_execution_graphs: int = Field(
        ..., 
        description="Number of active execution graphs",
        example=2
    )
    scheduler_status: Dict[str, Any] = Field(
        ..., 
        description="Task scheduler status",
        example={
            "queued_tasks": 5,
            "running_tasks": 3,
            "capacity_used": "60%",
            "max_concurrent": 10
        }
    )
    executor_status: Dict[str, Any] = Field(
        ..., 
        description="Agent executor status",
        example={
            "active_agents": 3,
            "busy_agents": 2,
            "idle_agents": 1,
            "total_tasks_completed": 147
        }
    )