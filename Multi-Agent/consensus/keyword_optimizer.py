"""Keyword optimization."""

from agents.consensus.schema import ConsensusRequest, OptimizedKeyword


def optimize_keywords(request: ConsensusRequest) -> list[OptimizedKeyword]:
    """Generate stronger technical, business, research, and emerging keywords."""

    domain = request.astra_output.shared_memory.metadata.domain
    existing = [item.term for item in request.astra_output.shared_memory.keywords]
    terms = [
        (f"{domain} workflow intelligence", "Technical", "Connects the domain to AI workflow execution."),
        ("evidence-backed decision automation", "Business", "Positions the product around trustworthy operational decisions."),
        ("gap-driven innovation planning", "Research", "Links GapFinder opportunities to systematic innovation research."),
        ("agentic execution strategy", "Emerging Technology", "Captures the multi-agent advisory workflow without claiming external evidence."),
        ("risk-aware product architecture", "Technical", "Reflects Critic and Strategy alignment around risk mitigation."),
    ]
    output = [
        OptimizedKeyword(
            keyword=term,
            category=category,
            why_it_matters=why,
            supporting_references=["ASTRA.shared_memory.keywords", "GapFinder.opportunities", "Critic.mitigation_strategies", "Strategy.technology_stack"],
        )
        for term, category, why in terms
        if term not in existing
    ]
    return output[:5]

