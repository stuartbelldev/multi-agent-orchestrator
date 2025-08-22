import asyncio
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Set
from uuid import UUID, uuid4

from ..models.domain import TaskDefinition, TaskStatus

class NodeStatus(str, Enum):

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"

@dataclass
class ExecutionNode:

    task: TaskDefinition
    id: UUID = field(default_factory=uuid4)
    dependencies: Set[UUID] = field(default_factory=set)
    dependents: Set[UUID] = field(default_factory=set)
    status: NodeStatus = NodeStatus.PENDING
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3

    def can_execute(self, completed_nodes: Set[UUID]) -> bool:

        if self.status != NodeStatus.PENDING:
            return False
        return self.dependencies.issubset(completed_nodes)

    def add_dependency(self, node_id: UUID) -> None:

        self.dependencies.add(node_id)

    def add_dependent(self, node_id: UUID) -> None:

        self.dependents.add(node_id)

class ExecutionGraph:

    def __init__(self):
        self.nodes: Dict[UUID, ExecutionNode] = {}
        self.completed_nodes: Set[UUID] = set()
        self.failed_nodes: Set[UUID] = set()
        self._lock = asyncio.Lock()

    def add_node(self, task: TaskDefinition, dependencies: Optional[List[UUID]] = None) -> UUID:

        node = ExecutionNode(task=task)

        if dependencies:
            for dep_id in dependencies:
                if dep_id in self.nodes:
                    node.add_dependency(dep_id)
                    self.nodes[dep_id].add_dependent(node.id)

        self.nodes[node.id] = node
        return node.id

    def get_ready_nodes(self) -> List[ExecutionNode]:

        ready_nodes = []
        for node in self.nodes.values():
            if node.can_execute(self.completed_nodes):
                ready_nodes.append(node)
        return ready_nodes

    async def mark_completed(self, node_id: UUID, result: Dict[str, Any]) -> None:

        async with self._lock:
            if node_id in self.nodes:
                self.nodes[node_id].status = NodeStatus.COMPLETED
                self.nodes[node_id].result = result
                self.completed_nodes.add(node_id)

    async def mark_failed(self, node_id: UUID, error: str) -> None:

        async with self._lock:
            if node_id in self.nodes:
                node = self.nodes[node_id]
                node.status = NodeStatus.FAILED
                node.error = error
                self.failed_nodes.add(node_id)

                await self._skip_dependents(node_id)

    async def _skip_dependents(self, failed_node_id: UUID) -> None:

        if failed_node_id not in self.nodes:
            return

        failed_node = self.nodes[failed_node_id]
        for dependent_id in failed_node.dependents:
            if dependent_id in self.nodes:
                dependent = self.nodes[dependent_id]
                if dependent.status == NodeStatus.PENDING:
                    dependent.status = NodeStatus.SKIPPED
                    await self._skip_dependents(dependent_id)

    def is_complete(self) -> bool:

        return all(
            node.status in [NodeStatus.COMPLETED, NodeStatus.FAILED, NodeStatus.SKIPPED]
            for node in self.nodes.values()
        )

    def get_results(self) -> Dict[UUID, Dict[str, Any]]:

        results = {}
        for node_id, node in self.nodes.items():
            if node.status == NodeStatus.COMPLETED and node.result:
                results[node_id] = {
                    "task_name": node.task.task_name,
                    "result": node.result,
                    "status": node.status.value
                }
            elif node.status == NodeStatus.FAILED:
                results[node_id] = {
                    "task_name": node.task.task_name,
                    "error": node.error,
                    "status": node.status.value
                }
        return results