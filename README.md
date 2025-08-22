# Multi-Agent Orchestration System

## Design Decisions

### Architecture Choices
- **Async-First Design**: Built on asyncio/aiohttp for high concurrency with minimal resource overhead
- **Modular Agent System**: Base class pattern enables pluggable agents without core system changes
- **Graph-Based Execution**: Directed Acyclic Graph (DAG) approach for complex workflow dependencies
- **Database Persistence**: SQLAlchemy async for task state management and recovery
- **REST API Layer**: FastAPI with automatic OpenAPI documentation for external integration

### Core Components
- **AgentOrchestrator**: Central coordination engine managing agent lifecycle and task distribution
- **TaskScheduler**: Priority queue with configurable concurrency limits
- **ExecutionGraph**: DAG processor handling task dependencies and parallel execution
- **Built-in Agents**: DataFetcher, TextProcessor, ChartGenerator as reference implementations

## Trade-offs Made Due to 24h Constraint

### Simplified Areas
- **Authentication**: No OAuth/JWT implementation - focused on core orchestration functionality
- **Monitoring**: Basic status endpoints instead of comprehensive metrics/alerting system
- **Error Handling**: Core retry logic without sophisticated circuit breakers or fallback strategies
- **Agent Discovery**: Manual registration instead of automatic service discovery
- **Persistence**: SQLite default instead of production database clustering/replication

### Technical Compromises
- **Configuration**: Environment variables instead of centralized configuration service
- **Logging**: Structured logging without distributed tracing integration
- **Testing**: Comprehensive functional tests but limited load/stress testing
- **Documentation**: Essential API docs without extensive architectural documentation
- **Deployment**: Local development setup without containerization or CI/CD pipeline

### Prioritized Features
1. **Core Orchestration**: Agent coordination and task execution with isolation
2. **REST API**: Complete CRUD operations for tasks and execution graphs
3. **Execution Graphs**: Complex workflow support with dependency resolution
4. **Persistence**: Task state management and result storage
5. **Error Recovery**: Retry mechanisms and timeout handling

## Project Time Allocation (8 Hours Total)

### Development Breakdown
- **Core Architecture & Models** (2 hours): Database models, domain objects, base agent structure
- **Orchestration Engine** (2.5 hours): AgentOrchestrator, TaskScheduler, ExecutionGraph implementation
- **API Layer Development** (1.5 hours): FastAPI routes, request/response models, error handling
- **Built-in Agents** (1 hour): DataFetcher, TextProcessor, ChartGenerator implementation
- **Testing & Validation** (0.5 hours): Comprehensive test suite and system validation
- **Documentation & Cleanup** (0.5 hours): API documentation, README, and code cleanup

## How to Run the System

### Prerequisites
- Python 3.10+
- Virtual environment support

### Installation & Setup
```bash
# Clone and navigate to project
cd multi-agent-orchestrator

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Start the System
```bash
# Launch the orchestration platform
python main.py

# Access points:
# - API Server: http://localhost:8000
# - Swagger UI: http://localhost:8000/docs
# - ReDoc: http://localhost:8000/redoc
```

## How to Test the System

### Automated Testing
```bash
# Comprehensive system verification and testing
python comprehensive_test.py
```

### Manual API Testing

#### 1. Submit Individual Task
```bash
curl -X POST "http://localhost:8000/orchestration/submit" \
  -H "Content-Type: application/json" \
  -d '{
    "task_name": "fetch_github_data",
    "agent_type": "data_fetcher", 
    "task_params": {
      "source_type": "url",
      "source_path": "https://api.github.com/users/octocat",
      "format": "json"
    }
  }'
```

#### 2. Submit Execution Graph
```bash
curl -X POST "http://localhost:8000/orchestration/execution-graphs" \
  -H "Content-Type: application/json" \
  -d '{
    "tasks": [
      {
        "task_name": "fetch_data",
        "agent_type": "data_fetcher",
        "task_params": {"source_type": "url", "source_path": "https://httpbin.org/json"}
      },
      {
        "task_name": "process_text", 
        "agent_type": "text_processor",
        "task_params": {"text": "sample text", "analysis_type": "sentiment"}
      }
    ],
    "dependencies": {"process_text": ["fetch_data"]}
  }'
```

#### 3. Monitor System
```bash
# System status
curl "http://localhost:8000/orchestration/system/status"

# Registered agents
curl "http://localhost:8000/orchestration/agents"

# Task status
curl "http://localhost:8000/orchestration/tasks/{task_id}"
```

### Built-in Agents
- **data_fetcher**: HTTP requests, file reading
- **text_processor**: Text analysis, keyword extraction
- **chart_generator**: Data visualization creation

### Start the System
```bash
# Launch the orchestration platform
python main.py

# Access points:
# - API Server: http://localhost:8000
# - Swagger UI: http://localhost:8000/docs
# - ReDoc: http://localhost:8000/redoc
```

## How to Test the System

### Automated Testing
```bash
# Comprehensive system verification and testing
python comprehensive_test.py
```

### Manual API Testing

#### 1. Submit Individual Task
```bash
curl -X POST "http://localhost:8000/orchestration/submit" \
  -H "Content-Type: application/json" \
  -d '{
    "task_name": "fetch_github_data",
    "agent_type": "data_fetcher", 
    "task_params": {
      "url": "https://api.github.com/users/octocat",
      "method": "GET"
    }
  }'
```

#### 2. Submit Execution Graph
```bash
curl -X POST "http://localhost:8000/orchestration/execution-graphs" \
  -H "Content-Type: application/json" \
  -d '{
    "tasks": [
      {
        "task_name": "fetch_data",
        "agent_type": "data_fetcher",
        "task_params": {"url": "https://httpbin.org/json"}
      },
      {
        "task_name": "process_text", 
        "agent_type": "text_processor",
        "task_params": {"operation": "analysis", "text": "sample"}
      }
    ],
    "dependencies": {"process_text": ["fetch_data"]}
  }'
```

#### 3. Monitor System
```bash
# System status
curl "http://localhost:8000/orchestration/system/status"

# Registered agents
curl "http://localhost:8000/orchestration/agents"

# Task status
curl "http://localhost:8000/orchestration/tasks/{task_id}"
```

### Built-in Agents
- **data_fetcher**: HTTP requests, file reading
- **text_processor**: Text analysis, keyword extraction
- **chart_generator**: Data visualization creation
