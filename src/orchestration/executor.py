import asyncio
from typing import Any, Dict, Optional
from uuid import UUID

from ..core.exceptions import AgentError, AgentExecutionError, TaskError
from ..core.logging import get_logger
from ..database.connection import get_database_manager
from ..models.domain import Agent, TaskDefinition, TaskStatus

logger = get_logger(__name__)

class AgentExecutor:

    def __init__(self):
        self.db = get_database_manager()
        self._running_tasks: Dict[UUID, asyncio.Task] = {}

    async def execute_agent(
        self,
        agent: Agent,
        task: TaskDefinition,
        timeout: Optional[int] = None
    ) -> Dict[str, Any]:

        task_timeout = timeout or task.timeout or 300

        logger.info(f"Executing agent {agent.agent_type} for task {task.task_name}")

        try:
            await self.db.update_task_status(str(task.task_id), TaskStatus.RUNNING.value)
            task.start()
        except Exception as e:
            logger.warning(f"Could not update task status to running: {e}")
            task.start()

        try:
            result = await asyncio.wait_for(
                self._execute_with_retries(agent, task),
                timeout=task_timeout
            )

            task.complete(result)
            try:
                await self.db.update_task_status(
                    str(task.task_id), 
                    TaskStatus.COMPLETED.value,
                    result=result
                )
            except Exception as e:
                logger.warning(f"Could not update task status to completed: {e}")

            logger.info(f"Agent {agent.agent_type} completed task {task.task_name}")
            return result

        except asyncio.TimeoutError:
            error_msg = f"Task {task.task_name} timed out after {task_timeout} seconds"
            logger.error(error_msg)
            task.fail(error_msg)
            try:
                await self.db.update_task_status(
                    str(task.task_id),
                    TaskStatus.FAILED.value,
                    error_message=error_msg
                )
            except Exception as e:
                logger.warning(f"Could not update task status to failed: {e}")
            raise TaskError(error_msg)

        except Exception as e:
            error_msg = f"Agent {agent.agent_type} failed: {str(e)}"
            logger.error(error_msg)
            task.fail(error_msg)
            try:
                await self.db.update_task_status(
                    str(task.task_id),
                    TaskStatus.FAILED.value,
                    error_message=error_msg
                )
            except Exception as db_e:
                logger.warning(f"Could not update task status to failed: {db_e}")
            raise AgentError(error_msg)

    async def _execute_with_retries(
        self,
        agent: Agent,
        task: TaskDefinition,
        max_retries: int = 3
    ) -> Dict[str, Any]:

        last_error = None

        for attempt in range(max_retries + 1):
            try:
                logger.debug(f"Attempt {attempt + 1}/{max_retries + 1} for task {task.task_name}")

                result = await agent.execute(task.task_params)

                if not isinstance(result, dict):
                    raise AgentError("Agent must return a dictionary result")

                return result

            except Exception as e:
                last_error = e
                if attempt < max_retries:
                    wait_time = 2 ** attempt
                    logger.warning(
                        f"Attempt {attempt + 1} failed for task {task.task_name}: {str(e)}. "
                        f"Retrying in {wait_time} seconds..."
                    )
                    await asyncio.sleep(wait_time)
                else:
                    logger.error(f"All attempts failed for task {task.task_name}")

        raise last_error

    async def execute_concurrent(
        self,
        executions: list[tuple[Agent, TaskDefinition]]
    ) -> Dict[UUID, Dict[str, Any]]:

        tasks = []
        task_ids = []

        for agent, task_def in executions:
            task = asyncio.create_task(
                self.execute_agent(agent, task_def)
            )
            tasks.append(task)
            task_ids.append(task_def.task_id)
            self._running_tasks[task_def.task_id] = task

        try:
            results = await asyncio.gather(*tasks, return_exceptions=True)

            execution_results = {}
            for i, (task_id, result) in enumerate(zip(task_ids, results)):
                if isinstance(result, Exception):
                    execution_results[task_id] = {
                        "error": str(result),
                        "status": "failed"
                    }
                else:
                    execution_results[task_id] = {
                        "result": result,
                        "status": "completed"
                    }

                if task_id in self._running_tasks:
                    del self._running_tasks[task_id]

            return execution_results

        except Exception as e:
            for task_id in task_ids:
                if task_id in self._running_tasks:
                    self._running_tasks[task_id].cancel()
                    del self._running_tasks[task_id]
            raise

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

            logger.info(f"Cancelled task {task_id}")
            return True

        return False

    def get_running_tasks(self) -> list[UUID]:

        return list(self._running_tasks.keys())

    async def shutdown(self) -> None:

        logger.info("Shutting down agent executor...")

        for task_id, task in self._running_tasks.items():
            task.cancel()
            await self.db.update_task_status(
                str(task_id),
                TaskStatus.CANCELLED.value,
                error_message="Executor shutdown"
            )

        self._running_tasks.clear()
        logger.info("Agent executor shutdown complete")