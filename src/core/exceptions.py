from typing import Any, Dict, Optional

class SystemError(Exception):

    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}

class ValidationError(SystemError):

    pass

class AgentError(SystemError):

    pass

class AgentNotFoundError(AgentError):

    pass

class AgentExecutionError(AgentError):

    pass

class AgentTimeoutError(AgentError):

    pass

class TaskError(SystemError):

    pass

class TaskNotFoundError(TaskError):

    pass

class TaskExecutionError(TaskError):

    pass

class OrchestrationError(SystemError):

    pass

class TaskTimeoutError(TaskError):

    pass

class DatabaseError(SystemError):

    pass

class ConfigurationError(SystemError):

    pass