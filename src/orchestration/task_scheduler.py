import asyncio
import heapq
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from uuid import UUID

from ..core.logging import get_logger
from ..database.connection import get_database_manager
from ..models.domain import TaskDefinition, TaskStatus

logger = get_logger(__name__)

class ScheduledTask:

    def __init__(self, task: TaskDefinition, scheduled_time: datetime):
        self.task = task
        self.scheduled_time = scheduled_time
        self.created_at = datetime.utcnow()

    def __lt__(self, other):
        if self.task.priority != other.task.priority:
            return self.task.priority > other.task.priority
        return self.scheduled_time < other.scheduled_time

class TaskScheduler:

    def __init__(self, max_concurrent_tasks: int = 10):
        self.max_concurrent_tasks = max_concurrent_tasks
        self._task_queue: List[ScheduledTask] = []
        self._running_tasks: Dict[UUID, asyncio.Task] = {}
        self._queue_lock = asyncio.Lock()
        self._scheduler_task: Optional[asyncio.Task] = None
        self._shutdown_event = asyncio.Event()
        self.db = get_database_manager()

    async def start(self) -> None:

        if self._scheduler_task and not self._scheduler_task.done():
            return

        logger.info("Starting task scheduler...")
        self._shutdown_event.clear()
        self._scheduler_task = asyncio.create_task(self._scheduler_loop())

    async def stop(self) -> None:

        logger.info("Stopping task scheduler...")
        self._shutdown_event.set()

        if self._scheduler_task and not self._scheduler_task.done():
            await self._scheduler_task

        for task_id, task in self._running_tasks.items():
            task.cancel()
            await self.db.update_task_status(
                str(task_id),
                TaskStatus.CANCELLED.value,
                error_message="Scheduler shutdown"
            )

        self._running_tasks.clear()
        logger.info("Task scheduler stopped")

    async def schedule_task(
        self,
        task: TaskDefinition,
        delay: Optional[timedelta] = None
    ) -> None:

        scheduled_time = datetime.utcnow()
        if delay:
            scheduled_time += delay

        scheduled_task = ScheduledTask(task, scheduled_time)

        async with self._queue_lock:
            heapq.heappush(self._task_queue, scheduled_task)
            logger.info(f"Scheduled task {task.task_name} for {scheduled_time}")

        await self.db.create_task(task.to_db_dict())

    async def schedule_immediate(self, task: TaskDefinition) -> None:

        await self.schedule_task(task)

    async def _scheduler_loop(self) -> None:

        logger.info("Task scheduler loop started")

        while not self._shutdown_event.is_set():
            try:
                await self._process_queue()
                await asyncio.sleep(1)
            except Exception as e:
                logger.error(f"Error in scheduler loop: {e}")
                await asyncio.sleep(5)

        logger.info("Task scheduler loop ended")

    async def _process_queue(self) -> None:

        now = datetime.utcnow()
        ready_tasks = []

        async with self._queue_lock:
            while (
                self._task_queue and 
                self._task_queue[0].scheduled_time <= now and
                len(self._running_tasks) < self.max_concurrent_tasks
            ):
                ready_tasks.append(heapq.heappop(self._task_queue))

        for scheduled_task in ready_tasks:
            if len(self._running_tasks) >= self.max_concurrent_tasks:
                async with self._queue_lock:
                    heapq.heappush(self._task_queue, scheduled_task)
                break

            await self._execute_task(scheduled_task.task)

        await self._cleanup_completed_tasks()

    async def _execute_task(self, task: TaskDefinition) -> None:

        logger.info(f"Starting execution of task {task.task_name}")

        execution_task = asyncio.create_task(
            self._run_task(task)
        )

        self._running_tasks[task.task_id] = execution_task

    async def _run_task(self, task: TaskDefinition) -> None:

        try:
            await self.db.update_task_status(
                str(task.task_id),
                TaskStatus.RUNNING.value
            )

            await asyncio.sleep(2)

            result = {"status": "completed", "message": f"Task {task.task_name} completed"}
            await self.db.update_task_status(
                str(task.task_id),
                TaskStatus.COMPLETED.value,
                result=result
            )

            logger.info(f"Task {task.task_name} completed successfully")

        except Exception as e:
            error_msg = f"Task {task.task_name} failed: {str(e)}"
            logger.error(error_msg)

            await self.db.update_task_status(
                str(task.task_id),
                TaskStatus.FAILED.value,
                error_message=error_msg
            )

    async def _cleanup_completed_tasks(self) -> None:

        completed_task_ids = []

        for task_id, task in self._running_tasks.items():
            if task.done():
                completed_task_ids.append(task_id)

        for task_id in completed_task_ids:
            del self._running_tasks[task_id]

    async def cancel_task(self, task_id: UUID) -> bool:

        if task_id in self._running_tasks:
            task = self._running_tasks[task_id]
            task.cancel()
            del self._running_tasks[task_id]

            await self.db.update_task_status(
                str(task_id),
                TaskStatus.CANCELLED.value,
                error_message="Task was cancelled"
            )

            logger.info(f"Cancelled running task {task_id}")
            return True

        async with self._queue_lock:
            for i, scheduled_task in enumerate(self._task_queue):
                if scheduled_task.task.task_id == task_id:
                    del self._task_queue[i]
                    heapq.heapify(self._task_queue)

                    await self.db.update_task_status(
                        str(task_id),
                        TaskStatus.CANCELLED.value,
                        error_message="Task was cancelled"
                    )

                    logger.info(f"Cancelled queued task {task_id}")
                    return True

        return False

    def get_queue_status(self) -> Dict[str, Any]:

        return {
            "queued_tasks": len(self._task_queue),
            "running_tasks": len(self._running_tasks),
            "max_concurrent": self.max_concurrent_tasks,
            "capacity_used": len(self._running_tasks) / self.max_concurrent_tasks
        }

    async def get_pending_tasks(self) -> List[Dict[str, Any]]:

        pending_tasks = []

        async with self._queue_lock:
            for scheduled_task in sorted(self._task_queue):
                pending_tasks.append({
                    "task_id": str(scheduled_task.task.task_id),
                    "task_name": scheduled_task.task.task_name,
                    "agent_type": scheduled_task.task.agent_type,
                    "priority": scheduled_task.task.priority,
                    "scheduled_time": scheduled_task.scheduled_time.isoformat(),
                    "status": "queued"
                })

        for task_id in self._running_tasks.keys():
            pending_tasks.append({
                "task_id": str(task_id),
                "status": "running"
            })

        return pending_tasks