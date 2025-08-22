import os
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings

class DatabaseConfig(BaseSettings):

    url: str = Field(default="sqlite:///./multi_agent_system.db", env="DATABASE_URL")
    echo: bool = Field(default=False, env="DATABASE_ECHO")
    pool_size: int = Field(default=5, env="DATABASE_POOL_SIZE")
    max_overflow: int = Field(default=10, env="DATABASE_MAX_OVERFLOW")

    class Config:
        env_prefix = "DB_"

class LoggingConfig(BaseSettings):

    level: str = Field(default="INFO", env="LOG_LEVEL")
    format: str = Field(
        default="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        env="LOG_FORMAT"
    )
    file_path: Optional[str] = Field(default=None, env="LOG_FILE")
    max_file_size: int = Field(default=10 * 1024 * 1024, env="LOG_MAX_SIZE")
    backup_count: int = Field(default=5, env="LOG_BACKUP_COUNT")

    class Config:
        env_prefix = "LOG_"

class AppConfig(BaseSettings):

    app_name: str = Field(default="Multi-Agent Orchestration System", env="APP_NAME")
    version: str = Field(default="2.0.0", env="APP_VERSION")
    debug: bool = Field(default=False, env="DEBUG")
    host: str = Field(default="0.0.0.0", env="HOST")
    port: int = Field(default=8000, env="PORT")

    max_workers: int = Field(default=10, env="MAX_WORKERS")
    task_timeout: int = Field(default=300, env="TASK_TIMEOUT")

    max_agents_per_type: int = Field(default=50, env="MAX_AGENTS_PER_TYPE")
    agent_idle_timeout: int = Field(default=600, env="AGENT_IDLE_TIMEOUT")

    database: DatabaseConfig = DatabaseConfig()

    logging: LoggingConfig = LoggingConfig()

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

config = AppConfig()