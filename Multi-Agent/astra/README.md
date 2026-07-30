# ASTRA - Idea Intelligence Agent

ASTRA is Agent 1 for InnovationOS AI. It converts an unstructured project idea into strict, validated, machine-readable project memory for downstream agents.

ASTRA does not search GitHub, patents, papers, products, startups, or news. It does not calculate similarity or innovation scores.

## Architecture

- `main.py`: FastAPI route for `POST /api/agents/astra/run`
- `service.py`: ASTRA orchestration, provider interface, LangChain provider, deterministic local analyzer
- `prompt.py`: system, developer, schema, output, and retry prompts
- `schema.py`: Pydantic v2 request, output, and shared-memory models
- `parser.py`: strict JSON extraction and Pydantic validation
- `validator.py`: business-rule validation
- `memory.py`: shared project memory builders
- `config.py`: environment-based configuration
- `utils.py`: request IDs, timing, small text helpers
- `tests.py`: pytest coverage for five project domains and the API endpoint

## Input

```json
{
  "project_title": "InnovationOS AI",
  "problem_statement": "Students spend hours searching patents, papers and GitHub before knowing whether their idea is unique.",
  "features": ["Multi-Agent System", "Innovation Report"],
  "target_users": ["Students", "Researchers", "Startups"],
  "goals": ["Reduce research time"],
  "tech_stack_hint": ["FastAPI", "LangChain"]
}
```

## Output

The response is an `AgentOutput` JSON object containing:

- `request_id`
- `shared_memory.metadata`
- `shared_memory.keywords`
- `shared_memory.claims`
- `shared_memory.technologies`
- `shared_memory.users`
- `shared_memory.summary`
- `shared_memory.missing_information`
- `shared_memory.confidence`

## Configuration

Default local mode:

```powershell
$env:ASTRA_LLM_PROVIDER="deterministic"
```

LangChain OpenAI mode:

```powershell
$env:ASTRA_LLM_PROVIDER="openai"
$env:ASTRA_OPENAI_API_KEY="your_api_key"
$env:ASTRA_MODEL_NAME="gpt-4o-mini"
```

## Run

```powershell
uvicorn app:app --reload
```

Then call:

```text
POST /api/agents/astra/run
```

## Test

```powershell
pytest
```

