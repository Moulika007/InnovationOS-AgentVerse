"""Cost analysis for Critic Agent."""

from agents.critic.schema import CostEstimate
from agents.evolution.schema import EvolutionOutput


def generate_cost_estimates(evolution_output: EvolutionOutput) -> list[CostEstimate]:
    """Estimate cost categories from architecture and technology recommendations."""

    high_complexity = any(item.complexity == "High" for item in evolution_output.architecture_changes)
    hard_features = sum(1 for item in evolution_output.feature_changes if item.implementation_difficulty == "High")
    api_mentions = any("API" in item.area or "api" in item.recommendation.lower() for item in evolution_output.technology_changes)
    
    tech_areas = [t.area for t in evolution_output.technology_changes]
    feat_names = [f.feature for f in evolution_output.feature_changes]
    arch_recs = [a.recommended_architecture for a in evolution_output.architecture_changes]

    t_str = ", ".join(tech_areas[:3]) if tech_areas else "services"
    f_str = ", ".join(feat_names[:3]) if feat_names else "features"
    a_str = arch_recs[0] if arch_recs else "modular architecture"

    return [
        CostEstimate(
            area="Infrastructure",
            level="High" if high_complexity else "Medium",
            rationale=f"Infrastructure cost driver for '{a_str}': hosting and orchestration of {t_str}.",
            cost_drivers=[f"Deployment for {a_str}", f"Compute for {t_str}", "Observability & logging"],
            reduction_strategy="Start with a single deployable service and add background workers as load demands.",
        ),
        CostEstimate(
            area="API",
            level="Medium" if api_mentions else "Low",
            rationale=f"API overhead for integration of {f_str}: requires rate-limiting, auth, and schema validation.",
            cost_drivers=[f"API gateways for {f_str}", "Authentication & JWT", "Rate-limiting middleware"],
            reduction_strategy="Use platform-level API gateway controls before custom gateway code.",
        ),
        CostEstimate(
            area="Storage",
            level="Low",
            rationale=f"Persistence footprint for {len(evolution_output.feature_changes)} features and evidence metadata.",
            cost_drivers=["SQLite/PostgreSQL database storage", "Evidence metadata records", "Audit logs"],
            reduction_strategy="Archive older workflow runs and keep active index compact.",
        ),
        CostEstimate(
            area="Vector Database",
            level="Medium" if len(tech_areas) > 2 else "Low",
            rationale=f"Vector search index for {t_str} embeddings.",
            cost_drivers=["FAISS/Chroma index memory", "Embedding cache persistence"],
            reduction_strategy="Deduplicate vectors and isolate embedding generation in Discovery only.",
        ),
        CostEstimate(
            area="Cloud Deployment",
            level="Medium",
            rationale=f"Deployment readiness for '{a_str}' including secrets, isolation, and health checks.",
            cost_drivers=["Container hosting", "Secrets management", "Health monitoring"],
            reduction_strategy="Deploy core services together before splitting into independent microservices.",
        ),
        CostEstimate(
            area="Maintenance",
            level="Medium",
            rationale=f"Ongoing schema contract alignment across {len(evolution_output.feature_changes)} features.",
            cost_drivers=["Cross-agent schema updates", "Regression testing upkeep", "DB migration scripts"],
            reduction_strategy="Version all agent schemas and automate compatibility tests on every build.",
        ),
        CostEstimate(
            area="Development Time",
            level="High" if hard_features > 0 else "Medium",
            rationale=f"Engineering effort for {hard_features} high-difficulty features ({f_str}).",
            cost_drivers=[f"Engineering hours for {f_str}", "Security & risk hardening", "Evidence verification logic"],
            reduction_strategy="Build core traceability first, then add high-difficulty features incrementally.",
        ),
    ]
