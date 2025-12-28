# Agentic Data Grokker

A minimal FastAPI app that hosts an Agno `AgentOS` instance for querying data.
The agent uses an OpenAI chat model, connects to a Postgres database via Agno
SQL tools, and exposes the combined AgentOS app with CORS enabled for
`https://os.agno.com`.

## What's in this repo
- `query_server.py` defines the query agent, AgentOS, and FastAPI app.
- `agno.db` is the local SQLite database used by the agent.

## Requirements
- Python 3.10+
- An OpenAI API key available as `OPENAI_API_KEY`

## Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install agno fastapi uvicorn
```

## Run the server
```bash
uvicorn query_server:app --reload --host 0.0.0.0 --port 8000
```

Then open `http://localhost:8000` or connect from `https://os.agno.com`.

## Configuration notes
- The agent uses `gpt-5.1` via `OpenAIChat`.
- SQL access is provided by `SQLTools` and uses the Postgres URL in
  `query_server.py` (`db_url`).
- CORS is restricted to `https://os.agno.com` by default.
- To connect to Local Postgres + PGVector (agnohq/pgvector) use this command
```bash
docker run -d   -e POSTGRES_DB=datagrokker   -e POSTGRES_USER=datagrokker   -e POSTGRES_PASSWORD=datagrokker   -e PGDATA=/var/lib/postgresql/data/pgdata   -v pgvolume:/var/lib/postgresql/data   -p 5532:5432   --name pgvector   agnohq/pgvector:16
```

## Query server behavior
The query server hosts a single agent named "Data Query Agent". It is instructed
to answer questions precisely, return tabular data as markdown tables, and also
provide a short textual summary when appropriate. The agent uses SQL tools to
run queries against the configured Postgres database.

## Project structure
```
.
├── agno.db
├── query_server.py
└── README.md
```
