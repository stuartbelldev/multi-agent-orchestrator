from contextlib import asynccontextmanager
from typing import AsyncGenerator, Optional

from sqlalchemy.ext.asyncio import (AsyncSession, async_sessionmaker,
                                    create_async_engine)
from sqlalchemy.pool import StaticPool

from ..core.config import config
from ..core.exceptions import DatabaseError
from ..core.logging import get_logger
from ..models.database import Base

logger = get_logger(__name__)

class DatabaseManager:

    def __init__(self, database_url: Optional[str] = None):
        self.database_url = database_url or config.database.url
        self.engine = None
        self.session_factory = None
        self._initialized = False

    async def initialize(self) -> None:

        if self._initialized:
            return

        try:
            if self.database_url.startswith("sqlite"):
                self.engine = create_async_engine(
                    self.database_url.replace("sqlite://", "sqlite+aiosqlite://"),
                    echo=config.database.echo,
                    poolclass=StaticPool,
                    connect_args={
                        "check_same_thread": False,
                    }
                )
            else:
                self.engine = create_async_engine(
                    self.database_url,
                    echo=config.database.echo,
                    pool_size=config.database.pool_size,
                    max_overflow=config.database.max_overflow,
                )

            self.session_factory = async_sessionmaker(
                bind=self.engine,
                class_=AsyncSession,
                expire_on_commit=False
            )

            async with self.engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)

            self._initialized = True
            logger.info(f"Database initialized: {self.database_url}")

        except Exception as e:
            logger.error(f"Failed to initialize database: {str(e)}")
            raise DatabaseError(f"Database initialization failed: {str(e)}")

    async def close(self) -> None:

        if self.engine:
            await self.engine.dispose()
            self._initialized = False
            logger.info("Database connections closed")

    @asynccontextmanager
    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:

        if not self._initialized:
            await self.initialize()

        async with self.session_factory() as session:
            try:
                yield session
            except Exception as e:
                await session.rollback()
                logger.error(f"Database session error: {str(e)}")
                raise
            finally:
                await session.close()

    async def create_task(self, task_data: dict) -> str:

        from .repositories import TaskRepository
        async with self.get_session() as session:
            repo = TaskRepository(session)
            return await repo.create_task(task_data)

    async def get_task(self, task_id: str) -> Optional[dict]:

        from .repositories import TaskRepository
        async with self.get_session() as session:
            repo = TaskRepository(session)
            return await repo.get_task(task_id)

    async def update_task_status(self, task_id: str, status: str, **kwargs) -> None:

        from .repositories import TaskRepository
        async with self.get_session() as session:
            repo = TaskRepository(session)
            return await repo.update_task_status(task_id, status, **kwargs)

_database_manager: Optional[DatabaseManager] = None

def get_database_manager() -> DatabaseManager:

    global _database_manager
    if _database_manager is None:
        _database_manager = DatabaseManager()
    return _database_manager

db_manager = get_database_manager()