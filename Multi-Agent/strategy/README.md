# Strategy Agent

Strategy is Agent 6 in InnovationOS AI. It receives only ASTRA, Discovery, GapFinder, Evolution, Critic, and shared-memory outputs, then produces an evidence-bound implementation strategy.

## Purpose

Strategy acts as CTO, solution architect, cloud architect, technical lead, and startup advisor. It is not a summarizer and does not search external services. Every recommendation includes references to previous-agent outputs.

## Architecture

The agent is split into strict Pydantic schemas, a service orchestrator, validation, SQLite persistence, shared-memory updates, and focused planning engines:

- `architecture_engine.py` creates high-level, component, service, data-flow, database, and agent-communication plans.
- `technology_engine.py` creates required stack decisions and trade-offs.
- `roadmap_engine.py` creates four phases and prioritized development tasks.
- `deployment_engine.py` creates infrastructure, deployment, and scalability plans.
- `cost_engine.py` creates low/medium/high cost estimates.
- `team_engine.py` creates team planning and success metrics.

## Roadmap Logic

The roadmap always contains four phases: architecture and risk closure, MVP workflows, deployment hardening, and production readiness. Phase content is derived from Evolution recommendations and Critic mitigations.

## Technology Recommendation

Technology decisions cover frontend, backend, database, authentication, vector database, caching, LLM, embedding model, cloud, deployment, monitoring, CI/CD, testing, and containerization. Strategy recommends concrete technology only when prior outputs support it; otherwise it recommends a conservative configurable class.

## Deployment Strategy

Deployment is local, staging, then production. CI/CD runs tests, schema checks, container build, staging deployment, smoke tests, and production promotion. Rollback keeps the previous image and uses backward-compatible database changes.

## Infrastructure Planning

Strategy starts with Python 3.11+, FastAPI, Pydantic v2, LangGraph, langchain-core, existing SQLite, and read-only FAISS. Docker is recommended for parity. Kubernetes is deferred until traffic or service count justifies it.

## Testing

`tests.py` covers healthcare, education, finance, agriculture, and automotive fixtures. Tests verify architecture generation, roadmap generation, task generation, shared-memory updates, schema validation, and SQLite persistence.

