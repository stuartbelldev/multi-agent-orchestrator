import asyncio
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from ...core.logging import get_logger
from ...models.domain import Agent, AgentCapability, AgentStatus

logger = get_logger(__name__)

class BaseAgent(Agent):

    def __init__(
        self,
        agent_type: str,
        capabilities: List[AgentCapability],
        description: str = "",
        max_concurrent_tasks: int = 1
    ):
        super().__init__(
            agent_type=agent_type,
            capabilities=capabilities,
            description=description
        )
        self.max_concurrent_tasks = max_concurrent_tasks
        self._current_tasks = 0
        self._task_lock = asyncio.Lock()

    async def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:

        async with self._task_lock:
            if self._current_tasks >= self.max_concurrent_tasks:
                raise RuntimeError(f"Agent {self.agent_type} is at capacity")

            self._current_tasks += 1
            self.status = AgentStatus.BUSY

        try:
            logger.info(f"Executing {self.agent_type} with parameters: {parameters}")

            await self._validate_parameters(parameters)

            result = await self._execute_impl(parameters)

            if not isinstance(result, dict):
                raise ValueError("Agent execution must return a dictionary")

            logger.info(f"Agent {self.agent_type} completed successfully")
            return result

        except Exception as e:
            self.status = AgentStatus.ERROR
            logger.error(f"Agent {self.agent_type} failed: {str(e)}")
            raise

        finally:
            async with self._task_lock:
                self._current_tasks -= 1
                if self._current_tasks == 0:
                    self.status = AgentStatus.IDLE

    @abstractmethod
    async def _execute_impl(self, parameters: Dict[str, Any]) -> Dict[str, Any]:

        pass

    async def _validate_parameters(self, parameters: Dict[str, Any]) -> None:

        pass

    def get_status(self) -> Dict[str, Any]:

        return {
            "agent_type": self.agent_type,
            "status": self.status.value,
            "current_tasks": self._current_tasks,
            "max_concurrent_tasks": self.max_concurrent_tasks,
            "capabilities": [cap.name for cap in self.capabilities],
            "description": self.description
        }