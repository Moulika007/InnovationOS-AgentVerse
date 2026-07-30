"""Business model optimization."""

from agents.consensus.schema import BusinessRecommendation, ConsensusRequest


def optimize_business_model(request: ConsensusRequest) -> list[BusinessRecommendation]:
    """Generate business model optimizations."""

    domain = request.astra_output.shared_memory.metadata.domain
    users = ", ".join(user.name for user in request.astra_output.shared_memory.users[:3]) or "target users"
    return [
        BusinessRecommendation(area="Market", recommendation=f"Start with the highest-pain {domain} workflow segment.", why="ASTRA identifies the domain and GapFinder identifies opportunity areas; a focused beachhead reduces launch risk.", supporting_references=["ASTRA.shared_memory.metadata", "GapFinder.opportunities"]),
        BusinessRecommendation(area="Pricing", recommendation="Use prototype pilots before fixed enterprise pricing.", why="Critic risks and Strategy roadmap suggest validating value before committing to heavy commercialization.", supporting_references=["Critic.readiness_scores", "Strategy.roadmap"]),
        BusinessRecommendation(area="Customers", recommendation=f"Prioritize {users}, then expand to adjacent operations and innovation teams.", why="Target users are already identified by ASTRA and can anchor early validation.", supporting_references=["ASTRA.shared_memory.users"]),
        BusinessRecommendation(area="Monetization", recommendation="Package evidence-backed planning, risk review, and execution roadmap as premium workflow modules.", why="The strongest value appears in cross-agent synthesis, not isolated analysis.", supporting_references=["Strategy.development_tasks", "Consensus.agreements"]),
        BusinessRecommendation(area="Distribution", recommendation="Use domain pilots, hackathon demos, and advisor-led enterprise proof-of-value cycles.", why="The optimized problem statement must work for investors, hackathons, and professional buyers.", supporting_references=["ASTRA.shared_memory.metadata", "Strategy.kpis"]),
        BusinessRecommendation(area="Partnerships", recommendation="Partner with domain experts for validation and implementation credibility.", why="Critic risk posture improves when domain assumptions are reviewed by practitioners.", supporting_references=["Critic.business_risks", "Critic.mitigation_strategies"]),
    ]
