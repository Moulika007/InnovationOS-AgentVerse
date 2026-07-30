# Critic Agent

Critic is Agent 5 in InnovationOS AI. It reviews the outputs from ASTRA, Discovery, GapFinder, and Evolution as a multidisciplinary technical, business, security, privacy, architecture, cost, and readiness review board.

## Purpose

Critic validates whether evolved improvements are realistic, scalable, secure, and worth building. It is not a code reviewer and not a chatbot. It never searches, calls external APIs, recreates vectors, or invents unsupported criticism.

## Architecture

- `schema.py`: Pydantic models for `Risk`, `Mitigation`, `SecurityIssue`, `ArchitectureReview`, `CostEstimate`, `ReadinessScore`, and `CriticOutput`.
- `validator.py`: validates previous-agent output alignment and evidence references.
- `risk_engine.py`: creates technical, business, implementation, AI, and legal risk records.
- `security_engine.py`: creates security and privacy issues.
- `cost_engine.py`: estimates infrastructure, API, storage, vector, cloud, maintenance, and development costs.
- `architecture_engine.py`: reviews architecture strengths, weaknesses, and hardening needs.
- `mitigation_engine.py`: creates one mitigation per risk.
- `database.py`: persists risks, mitigations, readiness scores, and architecture reviews.
- `memory.py`: appends `critic` findings to shared memory.
- `prompt.py` and `prompts/*.txt`: load prompt files and render context with LangChain `PromptTemplate`.
- `service.py`: orchestrates validation, review engines, persistence, parsing, and output.
- `main.py`: FastAPI router.

## Risk Categories

Critic reviews:

- Technical feasibility
- Business feasibility
- Implementation complexity
- Security
- Privacy
- Scalability
- AI reliability
- Patent and legal risk identification
- Cost
- Architecture readiness

Patent and legal findings are risk identifiers only and are not legal advice.

## Mitigation Engine

Every generated risk receives:

- Mitigation
- Priority
- Alternative solution
- Expected impact
- Owner role

## Readiness Scores

Critic returns four 0-100 scores:

- Technical Readiness
- Business Readiness
- Deployment Readiness
- Research Readiness

Scores are deterministic and derived from Evolution score, GapFinder confidence, evidence depth, warnings, and risk load.

## API

`POST /api/agents/critic/run`

Input:

```json
{
  "astra_output": {},
  "discovery_output": {},
  "gapfinder_output": {},
  "evolution_output": {}
}
```

Output is a strict `CriticOutput`.

## Workflow

The temporary workflow endpoint is:

```text
POST /api/workflow/run
```

It runs:

```text
ASTRA -> Discovery -> GapFinder -> Evolution -> Critic
```

It returns a combined JSON envelope with agent outputs, latest shared memory, execution time, execution order, warnings, and structured errors. If an agent fails, the workflow records the failure and stops gracefully.

## Database

Critic reads the existing SQLite database and creates only:

- `risk_analysis`
- `mitigation_plan`
- `readiness_scores`
- `architecture_reviews`

## Testing

Run:

```bash
python -m pytest agents/critic workflows
```

Tests cover healthcare, education, finance, agriculture, automotive, schema validity, risk generation, mitigation generation, readiness scores, shared memory updates, and workflow failure handling.
