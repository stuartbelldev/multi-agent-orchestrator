from contextlib import asynccontextmanager

import uvicorn

from src.api import create_app
from src.core.logging import get_logger
from src.orchestration.orchestrator import AgentOrchestrator

logger = get_logger(__name__)

orchestrator = None

@asynccontextmanager
async def lifespan(app):
    global orchestrator

    logger.info("Starting Multi-Agent Orchestration System...")

    try:
        orchestrator = AgentOrchestrator()
        await orchestrator.start()

        from src.agents.built_in import (ChartGeneratorAgent, DataFetcherAgent,
                                        TextProcessorAgent)
        
        orchestrator.register_agent(DataFetcherAgent())
        orchestrator.register_agent(TextProcessorAgent())
        orchestrator.register_agent(ChartGeneratorAgent())

        app.state.orchestrator = orchestrator

        logger.info("Orchestration system started successfully")
        yield

    except Exception as e:
        logger.error(f"Failed to start orchestration system: {e}")
        raise

    finally:
        logger.info("Shutting down Multi-Agent Orchestration System...")

        if orchestrator:
            try:
                await orchestrator.stop()
                logger.info("Orchestration system stopped successfully")
            except Exception as e:
                logger.error(f"Error during shutdown: {e}")

def create_application():
    app = create_app(lifespan=lifespan)
    return app

app = create_application()

def run_server():
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    run_server()