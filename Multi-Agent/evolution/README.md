# Evolution Agent

Evolution is Agent 4 in InnovationOS AI. It evolves the original idea into stronger, more differentiated product versions using only ASTRA output, Discovery evidence, and GapFinder opportunities.

## Purpose

Evolution is not a brainstorming chatbot. It is a deterministic product evolution engine. It never searches, calls APIs, creates embeddings, or invents evidence.

## Architecture

- `schema.py`: Pydantic models for versions, feature recommendations, technology recommendations, architecture recommendations, workflow recommendations, innovation opportunities, priorities, score, and output.
- `validator.py`: validates previous-agent outputs and evidence references.
- `version_engine.py`: generates Version 1 through Version 4.
- `feature_engine.py`: classifies features as keep, modify, merge, remove, replace, or add.
- `technology_engine.py`: recommends AI, database, architecture, API, deployment, UX, and scalability changes when supported by gaps.
- `architecture_engine.py`: creates current-to-recommended architecture guidance.
- `workflow_engine.py`: improves pipeline, automation, agent communication, and orchestration.
- `database.py`: persists Evolution results.
- `memory.py`: appends the `evolution` block to shared memory.
- `prompt.py` and `prompts/*.txt`: load prompts and render them with LangChain `PromptTemplate`.
- `service.py`: orchestrates validation, engines, persistence, parsing, and output.
- `main.py`: FastAPI router.

## Evolution Logic

Evolution reads:

- ASTRA project goals, claims, users, technologies, and business category.
- Discovery evidence, similarity scores, source types, URLs, metadata, and embedding IDs.
- GapFinder gaps, opportunity statements, opportunity scores, and priorities.

It then creates evidence-backed versions, recommendations, and priorities. Every output references GapFinder findings or Discovery embedding IDs.

## Versioning Strategy

- Version 1: Original idea preserved as the baseline.
- Version 2: Improved version aligned to top GapFinder opportunities.
- Version 3: Differentiated product system with traceability and architecture changes.
- Version 4: Future vision with research-grade and patent-ready opportunity paths.

## Feature Evolution

Features are classified as:

- Keep
- Modify
- Merge
- Remove
- Replace
- Add

The current implementation uses claims as feature-level inputs because Evolution never accepts raw user input.

## Technology Evolution

Technology recommendations cover:

- AI models
- Database
- Architecture
- Scalability

They are generated only from existing project technologies and GapFinder technology gaps.

## API

`POST /api/agents/evolution/run`

Input:

```json
{
  "astra_output": {},
  "discovery_output": {},
  "gapfinder_output": {}
}
```

Output is a strict `EvolutionOutput`.

## Database

Evolution reads the configured existing SQLite database and creates only:

- `evolution_versions`
- `feature_recommendations`
- `technology_recommendations`
- `architecture_recommendations`

## Vector Database

Evolution reads the configured FAISS index if present. It never recreates vectors and never generates embeddings.

## Testing

Run:

```bash
python -m pytest agents/evolution
```

Tests cover healthcare, education, finance, agriculture, and automotive. They verify version evolution, feature recommendations, architecture recommendations, shared memory updates, output schema validity, and database-backed execution.

## Folder Structure

```text
agents/evolution/
  main.py
  service.py
  schema.py
  version_engine.py
  feature_engine.py
  technology_engine.py
  architecture_engine.py
  workflow_engine.py
  validator.py
  memory.py
  prompt.py
  config.py
  README.md
  tests.py
```
