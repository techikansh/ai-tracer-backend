# AI-Tracer

AI-Tracer is an AI-powered requirements and test engineering application integrated with Jira. It is a hands-on project for learning agentic AI development.

## Features

- Fetch Jira tickets using the Atlassian MCP server.
- Refine requirements, acceptance criteria and definition of done.
- Generate manual test cases mapped to acceptance criteria.
- Identify requirement gaps, inconsistencies and missing test coverage.

## Tech Stack

- **Backend:** Python, FastAPI, uv
- **AI:** LangChain, OpenRouter, Pydantic
- **Integration:** Atlassian MCP
- **Planned:** LangGraph, React, Vite, PostgreSQL, SSE and Docker

## Getting Started

From the `backend` directory:

```bash
uv sync
```

Configure your `.env` file with your Jira and OpenRouter credentials, then start the backend:

```bash
uv run --env-file .env fastapi dev src/main.py
```

## Project Status

The Jira integration, backend ticket endpoints and all three AI agents have been implemented. LangGraph orchestration, human-in-the-loop approvals and the frontend are currently planned.
