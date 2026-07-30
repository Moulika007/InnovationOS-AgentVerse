"""Technology recommendation engine for Strategy Agent."""

from agents.strategy.schema import StrategyRequest, TechnologyRecommendation


AREAS = [
    "Frontend",
    "Backend",
    "Database",
    "Authentication",
    "Vector Database",
    "Caching",
    "LLM",
    "Embedding Model",
    "Cloud",
    "Deployment",
    "Monitoring",
    "CI/CD",
    "Testing Framework",
    "Containerization",
]


def generate_technology_recommendations(request: StrategyRequest) -> list[TechnologyRecommendation]:
    """Generate required technology decisions."""

    explicit = [tech.name for tech in request.astra_output.shared_memory.technologies if tech.explicit]
    evolved = {item.area.lower(): item for item in request.evolution_output.technology_changes}
    common_refs = ["ASTRA.shared_memory.technologies", "Evolution.technology_changes", "Critic.architecture_review"]
    defaults = {
        "Frontend": ("Evidence-bound web UI framework", ["Server-rendered templates", "Mobile app later"], ["Choice depends on existing product surface not specified by prior agents."]),
        "Backend": ("FastAPI with Pydantic v2", ["Django", "Flask"], ["FastAPI is already used by the platform; Django would add heavier conventions."]),
        "Database": ("Existing SQLite for current build, with relational migration path when scale requires it", ["PostgreSQL"], ["SQLite is simple and local; PostgreSQL is better for multi-user production concurrency."]),
        "Authentication": ("Standards-based authentication layer added before production", ["Managed identity provider", "Session-based auth"], ["Prior outputs do not name a provider, so provider choice should remain configurable."]),
        "Vector Database": ("Existing FAISS index in read-only mode", ["Managed vector database"], ["FAISS fits local evidence retrieval; managed vector stores simplify production operations."]),
        "Caching": ("Application-level cache for Discovery and expensive AI/evidence operations", ["Redis", "In-memory cache"], ["Redis adds infrastructure; in-memory cache is simpler but not shared across instances."]),
        "LLM": ("Configurable LLM provider behind structured output parsing", explicit or ["OpenAI-compatible chat model"], ["Provider must be configurable because prior outputs may name different model needs."]),
        "Embedding Model": ("Reuse Discovery embedding model and stored embedding IDs", ["Managed embedding API"], ["Reusing embeddings avoids unsupported vector recreation."]),
        "Cloud": ("Cloud-neutral deployment baseline", ["AWS", "Azure", "GCP"], ["No prior output selects a cloud provider; keep deployment portable."]),
        "Deployment": ("Containerized FastAPI service promoted through local, staging, production", ["Platform-as-a-service"], ["Containers improve parity; PaaS can reduce operations burden."]),
        "Monitoring": ("Structured logging plus request, latency, error, cost, and risk dashboards", ["OpenTelemetry stack", "Cloud-native monitoring"], ["Observability adds setup work but directly mitigates Critic operational risks."]),
        "CI/CD": ("Automated test, lint, schema validation, migration, and deployment pipeline", ["GitHub Actions", "GitLab CI"], ["Provider should follow the repository host; prior outputs do not require one."]),
        "Testing Framework": ("pytest with FastAPI TestClient and schema-level fixtures", ["unittest"], ["pytest matches existing tests and supports compact domain fixtures."]),
        "Containerization": ("Docker for repeatable local and production builds", ["No containers for prototype"], ["Docker adds build discipline; skipping it only fits throwaway prototypes."]),
    }
    recommendations: list[TechnologyRecommendation] = []
    for area in AREAS:
        base, alternatives, tradeoffs = defaults[area]
        evo = evolved.get(area.lower())
        recommendation = evo.recommendation if evo else base
        why = evo.why if evo else f"Selected because it supports {request.astra_output.shared_memory.metadata.project_title} without adding unsupported external assumptions."
        refs = common_refs + ([f"Evolution.technology_changes:{evo.area}"] if evo else [])
        recommendations.append(
            TechnologyRecommendation(
                area=area,
                recommendation=recommendation,
                why_selected=why,
                alternatives=alternatives,
                tradeoffs=tradeoffs,
                supporting_references=refs,
            )
        )
    return recommendations

