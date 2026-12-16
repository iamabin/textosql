# Text2SQL Agent

**A LangGraph-powered data analysis assistant that turns natural language questions into SQL queries, Python analysis, and visual reports.**

Built with LangChain, LangGraph, and FastAPI, this project uses SQLite databases from the BIRD dataset to explore agent-driven data analysis. A React frontend displays retrieved context, execution plans, generated code, and analysis reports. Users can review plans before execution and provide feedback to request a revised plan.

The workflow design is informed by [Spring AI Alibaba DataAgent](https://github.com/spring-ai-alibaba/DataAgent).

The project uses **Qwen 3.8 27B running locally through LM Studio**, connected to LangChain through an [OpenAI-compatible API](https://lmstudio.ai/docs/developer/core/server). The model handles task planning, SQL and Python code generation, and report generation. The model endpoint and identifier are configurable, allowing other compatible services to be used.

## Features

| Capability | Implementation |
| --- | --- |
| Retrieval-augmented context | Rewrites questions and retrieves business terminology and example question-answer pairs to support planning and SQL generation |
| Schema retrieval | Retrieves relevant tables and columns, then loads their metadata from PostgreSQL to build schema context |
| Relationship expansion | Follows foreign keys from candidate tables to include related tables and columns needed for JOINs |
| Task planning | Assesses whether a request is answerable and generates a structured plan with SQL, Python, and report steps |
| Human review | Pauses after planning for approval or replans based on user feedback |
| SQL queries | Generates SQLite SQL, executes it against the selected database, and displays the results in a table |
| Python analysis | Generates Python code from SQL results, runs it in Docker, and summarizes the output |
| Analysis reports | Combines execution results into Markdown reports with support for ECharts configurations |
| Live execution view | Streams node status and model output over SSE to a frontend timeline and node cards |

## Workflow

```mermaid
flowchart TD
    A[Question and database selection] --> B[Question rewriting and knowledge retrieval]
    B --> C[Table and column retrieval]
    C --> D[Foreign key expansion and schema construction]
    D --> E{Feasibility assessment}
    E -->|Answerable| F[Generate execution plan]
    E -->|Unsupported| Z[End and display assessment]
    F --> G{Human review}
    G -->|Request changes| F
    G -->|Approve| H[Dispatch plan steps]
    H --> I[Generate and execute SQL]
    I --> H
    H --> J[Generate Python, run in Docker, and interpret output]
    J --> H
    H --> K[Generate analysis report]
    K --> L[Render Markdown and ECharts]
```

The backend orchestrates the workflow through a 13-node `StateGraph`. `AgentState` carries retrieved context, the plan, step progress, and execution results. SQL and Python steps return to the dispatcher after execution; the report step summarizes the collected results and ends the workflow.

## Key Design Decisions

### 1. Combining semantic retrieval with foreign key relationships

PGVector searches are filtered by database and document type to retrieve candidate tables and columns separately. The system merges their relevance scores, keeps the highest score for each table, selects the top six tables, and loads their full column definitions from PostgreSQL.

Semantic similarity alone can miss related tables required for multi-table queries. The system therefore expands the context by one hop along the candidate tables' foreign keys, supplying tables, columns, and relationships for planning and SQL generation. See [schema retrieval](backend/app/graph/nodes/schema_recall.py) and [relationship expansion](backend/app/graph/nodes/table_relation.py).

### 2. Connecting model output to execution through structured plans

Pydantic defines the planning output structure, and its JSON Schema is passed to the model. Tool names are restricted to SQL, Python, and report nodes. Once parsed, the plan is dispatched one step at a time.

This turns model-generated task descriptions into validated execution data and allows the frontend to display the full plan before it runs. See the [plan schema](backend/app/schemas/plan.py) and [plan dispatcher](backend/app/graph/nodes/plan_execution.py).

### 3. Human-in-the-loop execution

The workflow interrupts before the human feedback node and saves its state under a `thread_id`. Approval resumes execution. Rejection sends the user's feedback back to the planner, which produces a revised plan and pauses for another review. A retry limit bounds the number of revisions.

The current implementation uses `MemorySaver` for in-process checkpoints during local demos. Run state is lost when the service restarts. See [graph construction](backend/app/graph/builder.py) and [run execution and resumption](backend/app/graph/executor.py).

### 4. Turning workflow events into visible progress

The backend consumes LangGraph's `messages`, `tasks`, and `updates` events and converts them into a shared SSE format. Events communicate node execution, success, failure, and requests for input, along with text fragments from selected generation nodes.

The frontend consumes the stream through POST requests and updates node cards and the timeline. A review pause ends the current request; a separate resume request continues the run. Automatic retries are disabled after a stream error to avoid submitting the same task again. See the [event executor](backend/app/graph/executor.py) and [frontend streaming client](frontend/src/features/agent/api.ts).

### 5. Running generated Python code in containers

Python steps consume SQL query results and run generated code in temporary Docker containers. Execution uses disabled networking, CPU, memory, and process limits, read-only input mounts, and a timeout. Standard output and standard error are returned to the workflow and frontend.

This provides execution isolation and output handling for generated code. Container cleanup after timeouts still needs improvement. See the [Python executor](backend/app/sandbox/python_executor.py).

## Tech Stack

| Layer | Technologies and purpose |
| --- | --- |
| Agent orchestration | LangGraph: state graphs, conditional routing, interrupts, and resumption |
| Local model inference | LM Studio, Qwen 3.8 27B |
| Models and retrieval | LangChain OpenAI integration, OpenAI-compatible APIs, LangChain PGVector |
| Backend | Python 3.13+, FastAPI, Pydantic, SQLAlchemy, SSE |
| Storage | PostgreSQL + pgvector for metadata, reference knowledge, and vectors; SQLite for query data |
| Code execution | Docker, Python subprocess |
| Frontend | React 18, TypeScript, Vite, Tailwind CSS |
| Presentation | React Markdown with GFM support, ECharts |
| Dependency management | uv, npm |

Chat and embedding models are configured separately. Chat requests currently include the `enable_thinking` extension parameter; check that the target service supports it when switching providers.

## Project Structure

```text
textosql/
├── backend/
│   ├── app/
│   │   ├── api/             # Run, resume, and health endpoints
│   │   ├── core/            # Configuration, model calls, and prompt loading
│   │   ├── db/              # PostgreSQL metadata models and connections
│   │   ├── datasets/        # BIRD database paths and SQLite execution
│   │   ├── graph/           # State, nodes, routing, and event execution
│   │   ├── prompts/         # Planning, SQL, Python, and report prompts
│   │   ├── repositories/    # Schema and reference knowledge queries
│   │   ├── retrieval/       # Embeddings and vector search
│   │   ├── sandbox/         # Python container execution
│   │   └── schemas/         # Request, plan, and node output schemas
│   ├── pyproject.toml
│   └── uv.lock
├── frontend/src/
│   ├── app/                # Application entry point
│   ├── components/         # Markdown and chart rendering
│   └── features/agent/     # Workspace, human review, node cards, and timeline
└── README.md
```

## Running Locally

### Prerequisites and data

You need Python 3.13+, uv, a Node.js/npm installation compatible with Vite 5, PostgreSQL with pgvector enabled, and chat and embedding model services. Python analysis steps also require a running Docker daemon and the configured execution image, which defaults to `continuumio/anaconda3:latest`.

The full workflow requires two types of data:

- **Query databases:** BIRD SQLite files at `${BIRD_DEV_ROOT}/${database_id}/${database_id}.sqlite`.
- **Retrieval data:** Table, column, foreign key, example question-answer, and terminology records in PostgreSQL, plus their vectors in the `bird_metadata` collection. Vector metadata links to source records through `databaseId`, `vectorType`, and table, column, or knowledge IDs.

Local helper scripts are available at `helper/import_bird.py` and `helper/embed_dataset.py`, but `helper/` is currently excluded by `.gitignore` and is not versioned. A fresh clone therefore requires additional data initialization. The startup instructions below assume the data has already been prepared.

### Connect the local model

Load Qwen 3.8 27B in LM Studio and start its local API server. Set the backend's `OPENAI_BASE_URL` to the server's `/v1` address, such as `http://127.0.0.1:1234/v1`, and set `CHAT_MODEL` to the identifier served by LM Studio.

The example below uses `qwen3.8-27b` as the model identifier; use the actual identifier shown in LM Studio and configure the API key according to the server's authentication settings. The embedding service uses separate `EMBEDDING_*` settings.

### Configure the backend

The current [configuration loader](backend/app/core/config.py) reads **`backend/.env.example`**. Environment variables with matching names override file values. Creating `backend/.env` alone does not load it automatically.

Adjust these settings for your environment. The values below are examples and placeholders; model services and databases must be provided separately.

```dotenv
APP_NAME=textosql
BIRD_DEV_ROOT=/absolute/path/to/dev_databases
POSTGRES_DSN=postgresql+psycopg://postgres:your-password@localhost:5432/text2sql

OPENAI_BASE_URL=http://127.0.0.1:1234/v1
OPENAI_API_KEY=your-chat-api-key
CHAT_MODEL=qwen3.8-27b
OPENAI_TIMEOUT_SECONDS=180

EMBEDDING_BASE_URL=http://127.0.0.1:1234/v1
EMBEDDING_API_KEY=your-embedding-api-key
EMBEDDING_MODEL=your-embedding-model
EMBEDDING_DIMENSIONS=1024

PYTHON_SANDBOX_MODE=docker
PYTHON_DOCKER_IMAGE=continuumio/anaconda3:latest
PYTHON_DOCKER_MEMORY_LIMIT=512m
PYTHON_TIMEOUT_SECONDS=60
```

Use the same embedding model that was used to build the vector collection. Regenerate retrieval vectors if you change that model. `EMBEDDING_DIMENSIONS` is used by the local embedding script to check vector dimensions.

### Start the services

From the project root, start the backend:

```bash
cd backend
uv sync --frozen
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

In a second terminal, start the frontend from the project root:

```bash
cd frontend
cp .env.example .env
npm ci
npm run dev
```

The frontend connects to the backend through `VITE_API_BASE_URL=http://127.0.0.1:8000` by default. Open `http://localhost:5173` for the workspace or `http://127.0.0.1:8000/docs` for the API documentation.

### Try the workflow

1. Select a database with initialized metadata and vectors, such as `california_schools`.
2. Enter a question and follow knowledge retrieval, schema construction, and plan generation.
3. Approve the plan in the review panel, or reject it with feedback to request a revised plan.
4. Inspect the generated SQL, query results, and any Python analysis and final report produced by the plan.

The frontend includes this example question:

> What is the highest percentage of K-12 students eligible for free meals among schools in Alameda County?

## API

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Service health check |
| POST | `/api/agent/runs` | Create a run and return an SSE stream |
| POST | `/api/agent/runs/{thread_id}/resume` | Submit a review decision, resume the run, and return an SSE stream |

Create a run:

```json
{
  "message": "What is the highest percentage of K-12 students eligible for free meals among schools in Alameda County?",
  "database_id": "california_schools"
}
```

Resume a run:

```json
{
  "approved": true,
  "feedback": ""
}
```

Set `approved` to `false` and provide `feedback` to request replanning. SSE event types include `node_update`, `completed`, and `error`. A `node_update` with status `input_required` indicates that human review is needed. Node failures can also be returned as `node_update` events with status `error`.

## Roadmap

- [ ] Version the data initialization scripts, tests, and environment setup to make the project reproducible from a fresh clone.
- [ ] Add screenshots and a demo recording covering plan review, SQL queries, and chart reports.
- [ ] Introduce a persistent checkpointer for run state management.
- [ ] Add read-only SQL constraints, query timeouts, and execution failure feedback, and improve container lifecycle management.
- [ ] Evaluate SQL execution accuracy, response latency, and model invocation cost on a fixed data split.

## References and Acknowledgements

- [Spring AI Alibaba DataAgent](https://github.com/spring-ai-alibaba/DataAgent): The main reference for the workflow design and data analysis agent approach.
- [LangGraph](https://github.com/langchain-ai/langgraph) and [LangChain](https://github.com/langchain-ai/langchain): Open-source frameworks used for state orchestration, model calls, and retrieval integration.
- [BIRD](https://bird-bench.github.io/): The source of the dataset used for local experiments.
