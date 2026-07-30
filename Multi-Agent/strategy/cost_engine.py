"""Cost estimation engine for Strategy Agent."""

from agents.strategy.schema import CostEstimate, StrategyRequest


def generate_cost_estimates(request: StrategyRequest) -> list[CostEstimate]:
    """Generate low/medium/high cost estimates."""

    critic_costs = {item.area: item for item in request.critic_output.cost_estimates}
    api_level = critic_costs.get("API").level if "API" in critic_costs else "Medium"
    storage_level = critic_costs.get("Storage").level if "Storage" in critic_costs else "Low"
    infrastructure_level = critic_costs.get("Infrastructure").level if "Infrastructure" in critic_costs else "Medium"
    return [
        CostEstimate(
            area="Infrastructure",
            level=infrastructure_level,
            rationale="Infrastructure cost depends on API hosting, observability, database, and optional worker capacity.",
            cost_drivers=["API runtime", "Monitoring", "Database", "Background workers"],
            controls=["Start with the smallest production shape that satisfies readiness requirements.", "Add Kubernetes only after scale demands it."],
            supporting_references=["Critic.cost_estimates:Infrastructure"],
        ),
        CostEstimate(
            area="API",
            level=api_level,
            rationale="AI/model API cost depends on workflow frequency and evidence-bound structured generation.",
            cost_drivers=["LLM calls", "Embedding operations already produced by Discovery", "Retry rate"],
            controls=["Cache stable evidence context.", "Limit retries to validation failures.", "Track per-request cost."],
            supporting_references=["Critic.cost_estimates:API", "Discovery.collections"],
        ),
        CostEstimate(
            area="Cloud",
            level="Medium",
            rationale="Cloud-neutral hosting keeps cost moderate until a provider and traffic profile are chosen.",
            cost_drivers=["Compute", "Network", "Managed database", "Logs"],
            controls=["Use staging schedules.", "Set log retention.", "Prefer managed basics before orchestration complexity."],
            supporting_references=["Strategy.cloud-neutral decision", "Critic.readiness_scores"],
        ),
        CostEstimate(
            area="Storage",
            level=storage_level,
            rationale="Current artifacts are structured JSON and vector indexes, so storage starts low and grows with reports and evidence.",
            cost_drivers=["SQLite or relational database size", "FAISS index size", "Generated reports"],
            controls=["Prune temporary artifacts.", "Archive old workflow outputs by retention policy."],
            supporting_references=["Discovery.collections.evidence.embedding_id", "Strategy database requirement"],
        ),
        CostEstimate(
            area="Development",
            level="High",
            rationale="Building secure evidence-bound workflows, UI, deployment, testing, and risk mitigation requires cross-functional engineering time.",
            cost_drivers=["Backend implementation", "AI workflow hardening", "Security", "Testing", "DevOps"],
            controls=["Build in four phases.", "Prioritize Critic mitigations and high-value Evolution changes first."],
            supporting_references=["Evolution.feature_changes", "Critic.mitigation_strategies"],
        ),
        CostEstimate(
            area="Maintenance",
            level="Medium",
            rationale="Maintenance is driven by model/provider changes, schema evolution, monitoring, and risk reviews.",
            cost_drivers=["Dependency upgrades", "Prompt/schema updates", "Monitoring", "Backups"],
            controls=["Keep prompts file-based.", "Use strict schemas.", "Automate tests and deployment checks."],
            supporting_references=["Strategy prompt requirement", "Critic.architecture_review"],
        ),
    ]

