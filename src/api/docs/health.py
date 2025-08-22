ROOT_DOC = {
    "summary": "API root endpoint with service overview",
    "description": "Root endpoint providing an overview of the Multi-Agent Orchestration System",
    "responses": {
        200: {
            "description": "Service overview retrieved successfully",
            "content": {
                "application/json": {
                    "example": {
                        "service": "Multi-Agent Orchestration System",
                        "version": "1.0.0",
                        "status": "online",
                        "documentation": {
                            "interactive_docs": "/docs",
                            "alternative_docs": "/redoc",
                            "openapi_spec": "/openapi.json"
                        },
                        "api_endpoints": {
                            "health": "/health",
                            "system": "/system",
                            "orchestration": "/orchestration"
                        },
                        "description": "Advanced AI orchestration platform with execution graphs and agent coordination"
                    }
                }
            }
        }
    }
}

HEALTH_CHECK_DOC = {
    "summary": "System health check endpoint",
    "description": "Health check endpoint for monitoring system status and component health",
    "responses": {
        200: {
            "description": "Health check completed successfully",
            "content": {
                "application/json": {
                    "examples": {
                        "healthy": {
                            "summary": "All systems healthy",
                            "value": {
                                "status": "healthy",
                                "timestamp": "2025-08-22T20:37:30.560693Z",
                                "components": {
                                    "api": "healthy",
                                    "database": "healthy",
                                    "orchestrator": "healthy"
                                }
                            }
                        },
                        "unhealthy": {
                            "summary": "System experiencing issues",
                            "value": {
                                "status": "unhealthy",
                                "timestamp": "2025-08-22T20:37:30.560693Z",
                                "error": "Database connection timeout",
                                "components": {
                                    "api": "healthy",
                                    "database": "unhealthy",
                                    "orchestrator": "degraded"
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
