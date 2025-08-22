import uuid
from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional

from sqlalchemy import JSON, Column, DateTime
from sqlalchemy import Enum as SQLEnum
from sqlalchemy import Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class TaskStatusEnum(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"

class Task(Base):

    __tablename__ = "tasks"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    task_name = Column(String(255), nullable=False)
    agent_type = Column(String(100), nullable=False)
    task_params = Column(JSON, default=dict)
    timeout = Column(Integer, nullable=True)
    status = Column(SQLEnum(TaskStatusEnum), default=TaskStatusEnum.PENDING)
    result = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    assigned_agent_id = Column(String, nullable=True)
    priority = Column(Integer, default=1)

    def to_dict(self) -> Dict[str, Any]:

        return {
            "task_id": self.id,
            "task_name": self.task_name,
            "agent_type": self.agent_type,
            "task_params": self.task_params,
            "status": self.status.value if isinstance(self.status, TaskStatusEnum) else self.status,
            "result": self.result,
            "error_message": self.error_message,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "assigned_agent_id": self.assigned_agent_id,
            "priority": self.priority
        }

class TaskHistory(Base):

    __tablename__ = "task_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(String, nullable=False)
    agent_type = Column(String(100), nullable=False)
    agent_id = Column(String, nullable=True)
    execution_time_ms = Column(Integer, nullable=True)
    memory_usage_mb = Column(Integer, nullable=True)
    status = Column(SQLEnum(TaskStatusEnum), nullable=False)
    error_type = Column(String(100), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:

        return {
            "id": self.id,
            "task_id": self.task_id,
            "agent_type": self.agent_type,
            "agent_id": self.agent_id,
            "execution_time_ms": self.execution_time_ms,
            "memory_usage_mb": self.memory_usage_mb,
            "status": self.status.value if isinstance(self.status, TaskStatusEnum) else self.status,
            "error_type": self.error_type,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None
        }