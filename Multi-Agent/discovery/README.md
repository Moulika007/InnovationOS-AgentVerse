# Discovery Agent - Evidence Discovery Agent

Discovery is Agent 2 for InnovationOS AI. It accepts only ASTRA structured output and searches real external sources for evidence related to every atomic claim.

Discovery does not judge innovation, calculate feasibility, suggest improvements, or generate fake evidence. If a source fails or an API key is missing, the output contains an empty result set plus a source error.

## Free-Tier And Public APIs

| Source | API | Key | Mandatory | How to obtain | Expected limits | Fallback |
|---|---|---|---|---|---|---|
| GitHub | `https://api.github.com` | `GITHUB_TOKEN` optional | No | GitHub Settings -> Developer settings -> Personal access token | 60 requests/hour unauthenticated; higher with token | Search unauthenticated, or return source error |
| Semantic Scholar | `https://api.semanticscholar.org` | None | No | No key required for most endpoints | Shared unauthenticated limits; throttling may apply | Source error |
| arXiv | `https://export.arxiv.org/api/query` | None | No | No key required | Polite low-volume use expected | Source error |
| OpenAlex | `https://api.openalex.org` | None | No | Optional `DISCOVERY_CONTACT_EMAIL` for polite pool | Free API limits apply | Source error |
| Crossref | `https://api.crossref.org` | None | No | Optional `DISCOVERY_CONTACT_EMAIL` for polite pool | Public/polite pool limits apply | Source error |
| PatentsView | `https://search.patentsview.org` | `PATENTSVIEW_API_KEY` | No | Request a free key from PatentsView when grants are open | 45 requests/minute per key | Skipped with source error if key missing |
| Products | DuckDuckGo public HTML | None | No | No key required | Best-effort public web search | Source error |
| News | GDELT Doc API | None | No | No key required | Public API throttling may apply | Source error |
| Startups | DuckDuckGo public HTML | None | No | No key required | Best-effort public web search | Source error |
| Government | Data.gov CKAN API | None | No | No key required | Public API throttling may apply | Source error |
| Hackathon | DuckDuckGo public HTML over Devpost/Hackster | None | No | No key required | Best-effort public web search | Source error |
| Technical Blogs | DuckDuckGo public HTML | None | No | No key required | Best-effort public web search | Source error |

## Architecture

- `main.py`: FastAPI route for `POST /api/agents/discovery/run`
- `service.py`: query generation, source orchestration, embedding, similarity, persistence
- `schema.py`: Pydantic v2 input/output schemas
- `services/*`: independent source, embedding, similarity, and cache services
- `database/innovation.db`: auto-created SQLite database
- `database/faiss.index`: auto-created FAISS index after embeddings are added

## Database

Discovery automatically creates:

- `search_history`
- `claims`
- `evidence`
- `api_logs`
- `source_errors`

## Embeddings And Similarity

Discovery uses local `sentence-transformers` with `all-MiniLM-L6-v2`. Similarity is computed mathematically with cosine similarity and stored with every evidence item. FAISS stores retrieved document embeddings for later fast vector search. These are local packages, not paid embedding APIs.

## Run

```powershell
uvicorn app:app --reload --port 8010
```

## Endpoint

```text
POST /api/agents/discovery/run
```

Input shape:

```json
{
  "astra_output": {
    "agent": "ASTRA",
    "version": "0.1.0",
    "request_id": "astra-request-id",
    "shared_memory": {}
  }
}
```

Use the full JSON response from ASTRA as `astra_output`.

## Test

```powershell
pytest agents/discovery
```

The unit tests use injected fake providers so they do not fabricate production evidence. Live API behavior is exercised by running the real FastAPI endpoint with dependencies and network access.
