SYSTEM_INFO_DOC = {
    "summary": "Get system information and configuration",
    "description": "Retrieve comprehensive system information and configuration details",
    "responses": {
        200: {
            "description": "System information retrieved successfully",
            "content": {
                "application/json": {
                    "example": {
                        "service_name": "Multi-Agent Orchestration System",
                        "version": "1.0.0",
                        "database": {
                            "url": "sqlite://***",
                            "echo": False,
                            "pool_size": 5,
                            "max_overflow": 10
                        },
                        "logging": {
                            "level": "INFO",
                            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
                        },
                        "orchestrator": {
                            "max_concurrent_tasks": 10,
                            "registered_agents": 3,
                            "active_graphs": 2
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
                        "detail": "Internal error: Failed to retrieve system info"
                    }
                }
            }
        }
    }
}

SYSTEM_METRICS_DOC = {
    "summary": "Get system performance metrics",
    "description": "Retrieve real-time performance metrics and statistics",
    "responses": {
        200: {
            "description": "System metrics retrieved successfully",
            "content": {
                "application/json": {
                    "example": {
                        "orchestrator": {
                            "running": True,
                            "uptime": "N/A"
                        },
                        "agents": {
                            "registered_count": 3,
                            "types": ["data_fetcher", "text_processor", "chart_generator"]
                        },
                        "tasks": {
                            "queued": 0,
                            "running": 0,
                            "capacity_used": 0.0
                        },
                        "execution_graphs": {
                            "active": 0
                        },
                        "database": {
                            "connected": True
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
                        "detail": "Internal error: Failed to retrieve metrics"
                    }
                }
            }
        }
    }
}

SYSTEM_SHUTDOWN_DOC = {
    "summary": "Initiate graceful system shutdown",
    "description": "Initiate a graceful shutdown of the orchestration system",
    "responses": {
        200: {
            "description": "System shutdown initiated successfully",
            "content": {
                "application/json": {
                    "example": {
                        "message": "System shutdown initiated",
                        "status": "shutting_down",
                        "timestamp": "2024-01-15T10:30:00Z"
                    }
                }
            }
        },
        500: {
            "description": "Internal server error during shutdown",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Internal error: Failed to initiate shutdown"
                    }
                }
            }
        }
    }
}
