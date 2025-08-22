import uuid
from abc import ABC, abstractmethod
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field

class AgentStatus(str, Enum):

    IDLE = "idle"
    BUSY = "busy"
    ERROR = "error"
    OFFLINE = "offline"

class TaskStatus(str, Enum):

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class AgentCapability(BaseModel):

    name: str
    description: str
    parameters: Dict[str, Any] = Field(default_factory=dict)

class TaskDefinition(BaseModel):

    task_id: UUID = Field(default_factory=uuid.uuid4)
    task_name: str
    agent_type: str
    task_params: Dict[str, Any] = Field(default_factory=dict)
    priority: int = Field(default=5, ge=1, le=10)
    timeout: Optional[int] = Field(default=300)
    status: TaskStatus = Field(default=TaskStatus.PENDING)
    result: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    def start(self) -> None:

        self.status = TaskStatus.RUNNING
        self.started_at = datetime.utcnow()

    def complete(self, result: Dict[str, Any]) -> None:

        self.status = TaskStatus.COMPLETED
        self.result = result
        self.completed_at = datetime.utcnow()

    def fail(self, error_message: str) -> None:

        self.status = TaskStatus.FAILED
        self.error_message = error_message
        self.completed_at = datetime.utcnow()

    def cancel(self) -> None:

        self.status = TaskStatus.CANCELLED
        self.completed_at = datetime.utcnow()

    def to_db_dict(self) -> Dict[str, Any]:

        return {
            "id": str(self.task_id),
            "task_name": self.task_name,
            "agent_type": self.agent_type,
            "task_params": self.task_params,
            "priority": self.priority,
            "timeout": self.timeout,
            "status": self.status.value,
            "result": self.result,
            "error_message": self.error_message,
            "created_at": self.created_at,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
        }

class TaskResult(BaseModel):

    task_id: UUID
    status: TaskStatus
    result: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    execution_time: Optional[float] = None
    agent_id: Optional[UUID] = None

class Agent(ABC):

    def __init__(
        self,
        agent_type: str,
        capabilities: Optional[List[AgentCapability]] = None,
        description: str = "",
        **kwargs: Any
    ) -> None:
        self.agent_id = kwargs.get("agent_id", uuid.uuid4())
        self.agent_type = agent_type
        self.capabilities = capabilities or []
        self.description = description
        self.status = AgentStatus.IDLE
        self.current_task_id: Optional[UUID] = None
        self.created_at = datetime.utcnow()
        self.last_activity = datetime.utcnow()

    @abstractmethod
    async def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:

        pass

    async def execute_task(self, task: TaskDefinition) -> Dict[str, Any]:

        return await self.execute(task.task_params)

    async def handle_task(self, task: TaskDefinition) -> TaskResult:

        start_time = datetime.utcnow()

        try:
            self.status = AgentStatus.BUSY
            self.current_task_id = task.task_id
            self.last_activity = datetime.utcnow()

            task.start()
            result = await self.execute_task(task)
            task.complete(result)

            execution_time = (datetime.utcnow() - start_time).total_seconds()

            return TaskResult(
                task_id=task.task_id,
                status=TaskStatus.COMPLETED,
                result=result,
                execution_time=execution_time,
                agent_id=self.agent_id
            )

        except Exception as e:
            task.fail(str(e))
            execution_time = (datetime.utcnow() - start_time).total_seconds()

            return TaskResult(
                task_id=task.task_id,
                status=TaskStatus.FAILED,
                error_message=str(e),
                execution_time=execution_time,
                agent_id=self.agent_id
            )

        finally:
            self.status = AgentStatus.IDLE
            self.current_task_id = None
            self.last_activity = datetime.utcnow()

    def to_dict(self) -> Dict[str, Any]:

        return {
            "agent_id": str(self.agent_id),
            "agent_type": self.agent_type,
            "capabilities": self.capabilities,
            "status": self.status.value,
            "current_task_id": str(self.current_task_id) if self.current_task_id else None,
            "created_at": self.created_at.isoformat(),
            "last_activity": self.last_activity.isoformat(),
        }