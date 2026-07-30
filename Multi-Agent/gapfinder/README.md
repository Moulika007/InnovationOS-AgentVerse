# GapFinder Agent

GapFinder is the Opportunity Intelligence Agent for InnovationOS AI. It analyzes only ASTRA shared memory and Discovery Agent evidence to answer: "What opportunities exist that current solutions have not solved?"

## Purpose

GapFinder is not a search agent and does not call external APIs. It converts Discovery evidence into deterministic claim coverage, gap findings, ranked opportunities, and shared memory updates for downstream agents.

## Architecture

- `schema.py`: Pydantic input/output models for `Gap`, `Opportunity`, `Coverage`, `GapAnalysis`, `OpportunityScore`, `Priority`, and `GapFinderOutput`.
- `validator.py`: input and output validation.
- `coverage.py`: similarity and coverage classification.
- `opportunity.py`: feature, technology, research, market, and business gap detection.
- `scoring.py`: opportunity score and priority ranking.
- `database.py`: SQLite persistence for `gap_analysis`, `opportunities`, and `coverage_analysis`.
- `memory.py`: appends `gapfinder` findings to shared project memory.
- `prompt.py` and `prompts/*.txt`: prompt files loaded at runtime and rendered through LangChain `PromptTemplate`.
- `service.py`: deterministic orchestration.
- `main.py`: FastAPI router.

## Gap Detection Logic

For every claim, GapFinder reads the Discovery evidence list, similarity scores, source types, metadata, URLs, and embedding IDs. It detects:

- Feature gaps when evidence is partial, weak, or absent.
- Technology gaps when ASTRA technologies are not visible in existing evidence.
- Research gaps when papers or patents are thin.
- Market gaps when target users or named segments are not represented in evidence text.
- Business gaps when business model or category positioning is not represented.

Every gap stores supporting Discovery embedding IDs and URLs.

## Coverage Logic

Coverage uses top similarity, average similarity, count of medium-or-higher matches, total evidence, and source diversity.

- High similarity starts at `0.78`.
- Medium similarity starts at `0.50`.
- Coverage status is one of `Already solved`, `Partially solved`, `Poorly implemented`, or `Missing entirely`.

## Opportunity Score

GapFinder calculates an `OpportunityScore`, not a novelty score. The score is a deterministic 0-100 weighted blend of:

- Technology gap
- Research gap
- Market gap
- Competition density
- Coverage
- Business opportunity

Priority is ranked from potential impact, ease of implementation, and business value.

## Database

GapFinder reads the configured existing SQLite database and creates only these new tables:

- `gap_analysis`
- `opportunities`
- `coverage_analysis`

It does not create a new database file.

## FAISS

GapFinder reads the configured FAISS index for metadata verification only. It never recreates, mutates, or adds vectors.

## API

`POST /api/agents/gapfinder/run`

Input:

```json
{
  "astra_output": {},
  "discovery_output": {}
}
```

Output is a strict `GapFinderOutput`.

## Testing

Run:

```bash
python -m pytest agents/gapfinder
```

Tests cover healthcare, education, finance, agriculture, and automotive scenarios and verify coverage, opportunity score, gap statements, SQLite persistence, and shared memory updates.
