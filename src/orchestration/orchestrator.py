import asyncio
from datetime import timedelta
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from ..core.exceptions import OrchestrationError
from ..core.logging import get_logger
from ..database.connection import get_database_manager
from ..models.domain import Agent, TaskDefinition, TaskStatus
from .execution_graph import ExecutionGraph, ExecutionNode, NodeStatus
from .executor import AgentExecutor
from .task_scheduler import TaskScheduler

logger = get_logger(__name__)

class AgentOrchestrator:

    def __init__(self, max_concurrent_tasks: int = 10):
        self.db = get_database_manager()
        self.executor = AgentExecutor()
        self.scheduler = TaskScheduler(max_concurrent_tasks)
        self._execution_graphs: Dict[UUID, ExecutionGraph] = {}
        self._agent_registry: Dict[str, Agent] = {}
        self._running = False

    async def start(self) -> None:

        if self._running:
            return

        logger.info("Starting agent orchestrator...")
        await self.db.initialize()
        await self.scheduler.start()
        self._running = True
        logger.info("Agent orchestrator started successfully")

    async def stop(self) -> None:

        if not self._running:
            return

        logger.info("Stopping agent orchestrator...")
        await self.scheduler.stop()
        await self.executor.shutdown()
        self._running = False
        logger.info("Agent orchestrator stopped")

    def register_agent(self, agent: Agent) -> None:

        self._agent_registry[agent.agent_type] = agent
        logger.info(f"Registered agent: {agent.agent_type}")

    def unregister_agent(self, agent_type: str) -> None:

        if agent_type in self._agent_registry:
            del self._agent_registry[agent_type]
            logger.info(f"Unregistered agent: {agent_type}")

    def get_registered_agents(self) -> List[str]:

        return list(self._agent_registry.keys())

    async def submit_task(
        self,
        task: TaskDefinition,
        delay: Optional[timedelta] = None
    ) -> UUID:

        if not self._running:
            raise OrchestrationError("Orchestrator is not running")

        if task.agent_type not in self._agent_registry:
            raise OrchestrationError(f"Agent type {task.agent_type} not registered")

        await self.scheduler.schedule_task(task, delay)
        logger.info(f"Submitted task {task.task_name} (ID: {task.task_id})")

        return task.task_id

    async def submit_execution_graph(
        self,
        tasks: List[TaskDefinition],
        dependencies: Optional[Dict[str, List[str]]] = None
    ) -> UUID:

        if not self._running:
            raise OrchestrationError("Orchestrator is not running")

        graph_id = uuid4()
        graph = ExecutionGraph()
        task_name_to_id = {}

        for task in tasks:
            if task.agent_type not in self._agent_registry:
                raise OrchestrationError(f"Agent type {task.agent_type} not registered")

            await self.db.create_task(task.to_db_dict())

            node_id = graph.add_node(task)
            task_name_to_id[task.task_name] = node_id

        if dependencies:
            for task_name, deps in dependencies.items():
                if task_name in task_name_to_id:
                    task_node_id = task_name_to_id[task_name]
                    for dep_name in deps:
                        if dep_name in task_name_to_id:
                            dep_node_id = task_name_to_id[dep_name]
                            graph.nodes[task_node_id].add_dependency(dep_node_id)
                            graph.nodes[dep_node_id].add_dependent(task_node_id)

        self._execution_graphs[graph_id] = graph

        asyncio.create_task(self._execute_graph(graph_id))

        logger.info(f"Submitted execution graph with {len(tasks)} tasks (ID: {graph_id})")
        return graph_id

    async def _execute_graph(self, graph_id: UUID) -> None:

        graph = self._execution_graphs.get(graph_id)
        if not graph:
            logger.error(f"Execution graph {graph_id} not found")
            return

        logger.info(f"Starting execution of graph {graph_id}")

        try:
            while not graph.is_complete():
                ready_nodes = graph.get_ready_nodes()

                if not ready_nodes:
                    await asyncio.sleep(1)
                    continue

                execution_tasks = []
                for node in ready_nodes:
                    node.status = NodeStatus.RUNNING
                    agent = self._agent_registry[node.task.agent_type]

                    task = asyncio.create_task(
                        self._execute_node(graph, node, agent)
                    )
                    execution_tasks.append(task)

                if execution_tasks:
                    await asyncio.gather(*execution_tasks, return_exceptions=True)

            logger.info(f"Execution graph {graph_id} completed")

        except Exception as e:
            logger.error(f"Error executing graph {graph_id}: {e}")

    async def _execute_node(
        self,
        graph: ExecutionGraph,
        node: ExecutionNode,
        agent: Agent
    ) -> None:

        try:
            enhanced_params = node.task.task_params.copy()

            for dep_id in node.dependencies:
                dep_node = graph.nodes.get(dep_id)
                if dep_node and dep_node.result:
                    enhanced_params[f"dependency_{dep_id}"] = dep_node.result

            enhanced_task = TaskDefinition(
                task_id=node.task.task_id,
                task_name=node.task.task_name,
                agent_type=node.task.agent_type,
                task_params=enhanced_params,
                priority=node.task.priority,
                timeout=node.task.timeout
            )

            result = await self.executor.execute_agent(agent, enhanced_task)
            await graph.mark_completed(node.id, result)

        except Exception as e:
            error_msg = str(e)
            logger.error(f"Node execution failed: {error_msg}")
            await graph.mark_failed(node.id, error_msg)

    async def cancel_task(self, task_id: UUID) -> bool:

        if await self.scheduler.cancel_task(task_id):
            return True

        return await self.executor.cancel_task(task_id)

    async def cancel_execution_graph(self, graph_id: UUID) -> bool:

        if graph_id not in self._execution_graphs:
            return False

        graph = self._execution_graphs[graph_id]

        for node in graph.nodes.values():
            if node.status in [NodeStatus.PENDING, NodeStatus.RUNNING]:
                await self.cancel_task(node.task.task_id)

        del self._execution_graphs[graph_id]
        logger.info(f"Cancelled execution graph {graph_id}")
        return True

    async def get_task_status(self, task_id: UUID) -> Optional[Dict[str, Any]]:

        task_data = await self.db.get_task(str(task_id))
        return task_data

    async def get_execution_graph_status(self, graph_id: UUID) -> Optional[Dict[str, Any]]:

        if graph_id not in self._execution_graphs:
            return None

        graph = self._execution_graphs[graph_id]

        return {
            "graph_id": str(graph_id),
            "total_nodes": len(graph.nodes),
            "completed_nodes": len(graph.completed_nodes),
            "failed_nodes": len(graph.failed_nodes),
            "is_complete": graph.is_complete(),
            "results": graph.get_results()
        }

    async def get_system_status(self) -> Dict[str, Any]:

        scheduler_status = self.scheduler.get_queue_status()
        running_tasks = self.executor.get_running_tasks()

        return {
            "orchestrator_running": self._running,
            "registered_agents": list(self._agent_registry.keys()),
            "active_execution_graphs": len(self._execution_graphs),
            "scheduler": scheduler_status,
            "executor": {
                "running_tasks": len(running_tasks),
                "task_ids": [str(tid) for tid in running_tasks]
            }
        }

    async def __aenter__(self):
        await self.start()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.stop()