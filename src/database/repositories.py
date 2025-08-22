from typing import Any, Dict, List, Optional

from sqlalchemy import and_, desc, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.exceptions import DatabaseError, TaskNotFoundError
from ..models.database import Task, TaskHistory

class BaseRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

class TaskRepository(BaseRepository):

    async def create_task(self, task_data: Dict[str, Any]) -> str:

        try:
            task = Task(**task_data)
            self.session.add(task)
            await self.session.commit()
            await self.session.refresh(task)
            return str(task.id)
        except Exception as e:
            await self.session.rollback()
            raise DatabaseError(f"Failed to create task: {str(e)}")

    async def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:

        try:
            stmt = select(Task).where(Task.id == task_id)
            result = await self.session.execute(stmt)
            task = result.scalar_one_or_none()

            if not task:
                return None

            return {
                "id": task.id,
                "task_name": task.task_name,
                "agent_type": task.agent_type,
                "task_params": task.task_params,
                "priority": task.priority,
                "timeout": task.timeout,
                "status": task.status.value,
                "result": task.result,
                "error_message": task.error_message,
                "created_at": task.created_at,
                "started_at": task.started_at,
                "completed_at": task.completed_at,
            }
        except Exception as e:
            raise DatabaseError(f"Failed to get task: {str(e)}")

    async def update_task_status(
        self,
        task_id: str,
        status: str,
        result: Optional[Dict[str, Any]] = None,
        error_message: Optional[str] = None
    ) -> None:

        try:
            update_data = {"status": status}
            if result is not None:
                update_data["result"] = result
            if error_message is not None:
                update_data["error_message"] = error_message

            stmt = update(Task).where(Task.id == task_id).values(**update_data)
            result = await self.session.execute(stmt)

            if result.rowcount == 0:
                raise TaskNotFoundError(f"Task {task_id} not found")

            await self.session.commit()
        except TaskNotFoundError:
            raise
        except Exception as e:
            await self.session.rollback()
            raise DatabaseError(f"Failed to update task status: {str(e)}")

    async def get_pending_tasks(self, limit: int = 100) -> List[Dict[str, Any]]:

        try:
            stmt = (
                select(Task)
                .where(Task.status == "pending")
                .order_by(desc(Task.priority), Task.created_at)
                .limit(limit)
            )
            result = await self.session.execute(stmt)
            tasks = result.scalars().all()

            return [
                {
                    "id": task.id,
                    "task_name": task.task_name,
                    "agent_type": task.agent_type,
                    "task_params": task.task_params,
                    "priority": task.priority,
                    "timeout": task.timeout,
                    "status": task.status.value,
                    "created_at": task.created_at,
                }
                for task in tasks
            ]
        except Exception as e:
            raise DatabaseError(f"Failed to get pending tasks: {str(e)}")

    async def get_task_history(self, task_id: str) -> List[Dict[str, Any]]:

        try:
            stmt = (
                select(TaskHistory)
                .where(TaskHistory.task_id == task_id)
                .order_by(TaskHistory.created_at)
            )
            result = await self.session.execute(stmt)
            history = result.scalars().all()

            return [
                {
                    "id": h.id,
                    "task_id": h.task_id,
                    "agent_id": h.agent_id,
                    "status": h.status.value,
                    "result": h.result,
                    "error_message": h.error_message,
                    "execution_time": h.execution_time,
                    "created_at": h.created_at,
                }
                for h in history
            ]
        except Exception as e:
            raise DatabaseError(f"Failed to get task history: {str(e)}")