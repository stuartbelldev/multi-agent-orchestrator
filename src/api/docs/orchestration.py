SUBMIT_TASK_DOC = {
    "summary": "Submit a task for execution",
    "description": "Submit a new task to the multi-agent orchestration system",
    "responses": {
        200: {
            "description": "Task submitted successfully",
            "content": {
                "application/json": {
                    "example": {
                        "task_id": "123e4567-e89b-12d3-a456-426614174000",
                        "status": "submitted",
                        "message": "Task analyze_data submitted successfully"
                    }
                }
            }
        },
        400: {
            "description": "Invalid task request or orchestration error",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Agent type 'invalid_agent' not found"
                    }
                }
            }
        },
        500: {
            "description": "Internal server error",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Internal error: Database connection failed"
                    }
                }
            }
        }
    }
}

EXECUTION_GRAPH_DOC = {
    "summary": "Submit an execution graph of tasks",
    "description": "Submit a complex execution graph with multiple tasks and dependencies",
    "responses": {
        200: {
            "description": "Execution graph submitted successfully",
            "content": {
                "application/json": {
                    "example": {
                        "graph_id": "456e7890-e89b-12d3-a456-426614174001",
                        "status": "submitted",
                        "task_count": 3,
                        "message": "Execution graph with 3 tasks submitted successfully"
                    }
                }
            }
        },
        400: {
            "description": "Invalid execution graph or dependency error",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Circular dependency detected in task graph"
                    }
                }
            }
        },
        500: {
            "description": "Internal server error",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Internal error: Failed to process execution graph"
                    }
                }
            }
        }
    }
}

TASK_STATUS_DOC = {
    "summary": "Get task status and details",
    "description": "Retrieve the current status and details of a specific task by its ID",
    "responses": {
        200: {
            "description": "Task status retrieved successfully",
            "content": {
                "application/json": {
                    "example": {
                        "id": "123e4567-e89b-12d3-a456-426614174000",
                        "task_name": "analyze_data",
                        "agent_type": "data_fetcher",
                        "task_params": {"url": "https://api.example.com/data"},
                        "priority": 5,
                        "timeout": 300,
                        "status": "completed",
                        "result": {"status": "completed", "message": "Task analyze_data completed"},
                        "error_message": None,
                        "created_at": "2025-08-22T10:30:00Z",
                        "started_at": None,
                        "completed_at": None
                    }
                }
            }
        },
        404: {
            "description": "Task not found",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Task not found"
                    }
                }
            }
        },
        500: {
            "description": "Internal server error",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Internal error: Database query failed"
                    }
                }
            }
        }
    }
}

EXECUTION_GRAPH_STATUS_DOC = {
    "summary": "Get execution graph status and progress",
    "description": "Retrieve the current status and progress of an execution graph by its ID",
    "responses": {
        200: {
            "description": "Execution graph status retrieved successfully",
            "content": {
                "application/json": {
                    "example": {
                        "graph_id": "456e7890-e89b-12d3-a456-426614174001",
                        "status": "running",
                        "created_at": "2024-01-15T10:30:00Z",
                        "started_at": "2024-01-15T10:30:02Z",
                        "total_tasks": 3,
                        "completed_tasks": 1,
                        "running_tasks": 1,
                        "pending_tasks": 1,
                        "failed_tasks": 0,
                        "progress_percentage": 33.3
                    }
                }
            }
        },
        404: {
            "description": "Execution graph not found",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Execution graph not found"
                    }
                }
            }
        },
        500: {
            "description": "Internal server error",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Internal error: Failed to retrieve graph status"
                    }
                }
            }
        }
    }
}

CANCEL_TASK_DOC = {
    "summary": "Cancel a running or pending task",
    "description": "Cancel a specific task by its ID",
    "responses": {
        200: {
            "description": "Task cancelled successfully",
            "content": {
                "application/json": {
                    "example": {
                        "message": "Task 123e4567-e89b-12d3-a456-426614174000 cancelled successfully"
                    }
                }
            }
        },
        404: {
            "description": "Task not found or already completed",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Task not found or already completed"
                    }
                }
            }
        },
        500: {
            "description": "Internal server error",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Internal error: Failed to cancel task"
                    }
                }
            }
        }
    }
}

CANCEL_EXECUTION_GRAPH_DOC = {
    "summary": "Cancel an execution graph and all its tasks",
    "description": "Cancel an entire execution graph and all its associated tasks",
    "responses": {
        200: {
            "description": "Execution graph cancelled successfully",
            "content": {
                "application/json": {
                    "example": {
                        "message": "Execution graph 456e7890-e89b-12d3-a456-426614174001 cancelled successfully"
                    }
                }
            }
        },
        404: {
            "description": "Execution graph not found",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Execution graph not found"
                    }
                }
            }
        },
        500: {
            "description": "Internal server error",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Internal error: Failed to cancel execution graph"
                    }
                }
            }
        }
    }
}

SYSTEM_STATUS_DOC = {
    "summary": "Get orchestration system status",
    "description": "Retrieve comprehensive status information about the orchestration system",
    "responses": {
        200: {
            "description": "System status retrieved successfully",
            "content": {
                "application/json": {
                    "example": {
                        "orchestrator_running": True,
                        "registered_agents": [
                            "data_fetcher",
                            "text_processor", 
                            "chart_generator"
                        ],
                        "active_execution_graphs": 0,
                        "scheduler_status": {
                            "queued_tasks": 0,
                            "running_tasks": 0,
                            "max_concurrent": 10,
                            "capacity_used": 0.0
                        },
                        "executor_status": {
                            "running_tasks": 0,
                            "task_ids": []
                        }
                    }
                }
            }
        },
        500: {
            "description": "Internal server error",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Internal error: Failed to retrieve system status"
                    }
                }
            }
        }
    }
}

LIST_AGENTS_DOC = {
    "summary": "List registered agents",
    "description": "Retrieve a list of all agents registered in the orchestration system",
    "responses": {
        200: {
            "description": "Registered agents retrieved successfully",
            "content": {
                "application/json": {
                    "example": {
                        "agents": [
                            "data_fetcher",
                            "text_processor",
                            "chart_generator"
                        ],
                        "count": 3
                    }
                }
            }
        },
        500: {
            "description": "Internal server error",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Internal error: Failed to retrieve agents"
                    }
                }
            }
        }
    }
}

LIST_PENDING_TASKS_DOC = {
    "summary": "List pending tasks in the system",
    "description": "Retrieve a list of tasks currently pending execution in the system",
    "responses": {
        200: {
            "description": "Pending tasks retrieved successfully",
            "content": {
                "application/json": {
                    "example": {
                        "tasks": [
                            {
                                "task_id": "123e4567-e89b-12d3-a456-426614174000",
                                "task_name": "process_data",
                                "agent_type": "data_fetcher",
                                "priority": 1,
                                "created_at": "2024-01-15T10:25:00Z",
                                "scheduled_for": "2024-01-15T10:30:00Z",
                                "status": "pending"
                            }
                        ],
                        "count": 1,
                        "total_pending": 5,
                        "showing_limit": 100
                    }
                }
            }
        },
        500: {
            "description": "Internal server error",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Internal error: Failed to retrieve pending tasks"
                    }
                }
            }
        }
    }
}

LIST_EXECUTION_GRAPHS_DOC = {
    "summary": "List active execution graphs",
    "description": "Retrieve a list of all execution graphs currently active in the system",
    "responses": {
        200: {
            "description": "Active execution graphs retrieved successfully",
            "content": {
                "application/json": {
                    "example": {
                        "execution_graphs": [
                            {
                                "graph_id": "456e7890-e89b-12d3-a456-426614174001",
                                "total_nodes": 3,
                                "completed_nodes": 1,
                                "is_complete": False,
                                "status": "running",
                                "created_at": "2024-01-15T10:30:00Z",
                                "progress_percentage": 33.3
                            }
                        ],
                        "count": 1
                    }
                }
            }
        },
        500: {
            "description": "Internal server error",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Internal error: Failed to retrieve execution graphs"
                    }
                }
            }
        }
    }
}
