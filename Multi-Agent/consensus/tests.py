"""Tests for Consensus & Innovation Advisor."""

from pathlib import Path

from agents.astra.schema import AgentOutput, Claim, Keyword, ProjectMetadata, SharedProjectMemory, Stakeholder, Technology
from agents.consensus.config import ConsensusSettings
from agents.consensus.schema import ConsensusRequest
from agents.consensus.service import ConsensusService
from agents.critic.config import CriticSettings
from agents.critic.schema import CriticRequest
from agents.critic.service import CriticService
from agents.discovery.schema import DiscoveryOutput, EvidenceCollection, EvidenceItem
from agents.discovery.services.cache import DiscoveryDatabase
from agents.evolution.config import EvolutionSettings
from agents.evolution.schema import EvolutionRequest
from agents.evolution.service import EvolutionService
from agents.gapfinder.config import GapFinderSettings
from agents.gapfinder.schema import GapFinderRequest
from agents.gapfinder.service import GapFinderService
from agents.strategy.config import StrategySettings
from agents.strategy.schema import StrategyRequest
from agents.strategy.service import StrategyService


def astra_output(domain: str, claim_text: str) -> AgentOutput:
    """Build ASTRA fixture."""

    metadata = ProjectMetadata(
        project_title=f"{domain} Consensus Platform",
        domain=domain,
        industry=domain,
        sub_domain=f"{domain} Intelligence",
        business_category="Analytics Product",
        maturity="Idea",
        problem=claim_text,
        proposed_solution="A product that turns evidence into executive innovation decisions.",
        objectives=["Resolve strategy disagreements", "Optimize innovation direction"],
        expected_outputs=["Consensus", "Optimized project"],
    )
    memory = SharedProjectMemory(
        metadata=metadata,
        keywords=[Keyword(term=domain, category="domain", relevance=0.8), Keyword(term="AI", category="technical", relevance=0.8)],
        claims=[Claim(id="CLM-001", text=claim_text, source_field="problem_statement", verifiability="Previous-agent evidence")],
        technologies=[Technology(name="LLM", category="AI", explicit=True, evidence="test")],
        users=[Stakeholder(name=f"{domain} Users", role="target_user", description="Domain users")],
        summary="Test shared memory.",
        missing_information=[],
        confidence=0.8,
    )
    return AgentOutput(request_id=f"astra-{domain.lower()}", shared_memory=memory)


def discovery_output(astra: AgentOutput, domain: str) -> DiscoveryOutput:
    """Build Discovery fixture."""

    claim = astra.shared_memory.claims[0]
    evidence = [
        EvidenceItem(
            claim_id=claim.id,
            source_type="products",
            title=f"{domain} workflow product",
            description="A partial product with limited traceability and security detail.",
            url=f"https://example.com/{domain.lower()}/product",
            similarity_score=0.64,
            retrieved_at="2026-07-29T00:00:00+00:00",
            embedding_id=f"emb-{domain.lower()}-1",
            metadata={"category": "product"},
        ),
        EvidenceItem(
            claim_id=claim.id,
            source_type="github",
            title=f"{domain} workflow repository",
            description="Implementation evidence with permissive license metadata.",
            url=f"https://github.com/example/{domain.lower()}-workflow",
            similarity_score=0.44,
            retrieved_at="2026-07-29T00:00:00+00:00",
            embedding_id=f"emb-{domain.lower()}-2",
            metadata={"license": "MIT"},
        ),
    ]
    return DiscoveryOutput(
        request_id=f"discovery-{domain.lower()}",
        astra_request_id=astra.request_id,
        collections=[EvidenceCollection(claim=claim, query=claim.text, evidence=evidence, metadata=[])],
    )


def run_consensus_for_domain(tmp_path: Path, domain: str):
    """Run previous agents and Consensus for a domain."""

    db_path = tmp_path / "innovation.db"
    DiscoveryDatabase(db_path)
    astra = astra_output(domain, f"{domain} users need secure evidence-backed executive innovation decisions.")
    discovery = discovery_output(astra, domain)
    gapfinder = GapFinderService(
        settings=GapFinderSettings(database_path=db_path, faiss_index_path=tmp_path / "faiss.index")
    ).run(GapFinderRequest(astra_output=astra, discovery_output=discovery), f"gapfinder-{domain.lower()}")
    evolution = EvolutionService(
        settings=EvolutionSettings(database_path=db_path, faiss_index_path=tmp_path / "faiss.index")
    ).run(
        EvolutionRequest(astra_output=astra, discovery_output=discovery, gapfinder_output=gapfinder),
        f"evolution-{domain.lower()}",
    )
    critic = CriticService(settings=CriticSettings(database_path=db_path, faiss_index_path=tmp_path / "faiss.index")).run(
        CriticRequest(
            astra_output=astra,
            discovery_output=discovery,
            gapfinder_output=gapfinder,
            evolution_output=evolution,
        ),
        f"critic-{domain.lower()}",
    )
    strategy = StrategyService(settings=StrategySettings(database_path=db_path, faiss_index_path=tmp_path / "faiss.index")).run(
        StrategyRequest(
            astra_output=astra,
            discovery_output=discovery,
            gapfinder_output=gapfinder,
            evolution_output=evolution,
            critic_output=critic,
        ),
        f"strategy-{domain.lower()}",
    )
    consensus = ConsensusService(settings=ConsensusSettings(database_path=db_path, faiss_index_path=tmp_path / "faiss.index")).run(
        ConsensusRequest(
            astra_output=astra,
            discovery_output=discovery,
            gapfinder_output=gapfinder,
            evolution_output=evolution,
            critic_output=critic,
            strategy_output=strategy,
        ),
        f"consensus-{domain.lower()}",
    )
    return consensus


def test_consensus_generation_and_conflict_resolution(tmp_path: Path) -> None:
    output = run_consensus_for_domain(tmp_path, "Healthcare")

    assert output.agent == "CONSENSUS"
    assert output.opinion_matrix
    assert output.agreement_matrix
    assert output.conflict_matrix
    assert output.conflict_resolutions
    assert output.consensus


def test_title_keyword_and_problem_optimization(tmp_path: Path) -> None:
    output = run_consensus_for_domain(tmp_path, "Education")

    assert output.optimized_title.selected_title
    assert output.optimized_keywords
    assert output.optimized_problem_statement.professional
    assert output.optimized_problem_statement.investor_friendly


def test_feature_architecture_and_business_optimization(tmp_path: Path) -> None:
    output = run_consensus_for_domain(tmp_path, "Finance")

    assert output.optimized_features
    assert output.optimized_architecture.recommended_architecture
    assert output.optimized_business_model
    assert output.innovation_opportunities


def test_shared_memory_update_and_metrics(tmp_path: Path) -> None:
    output = run_consensus_for_domain(tmp_path, "Agriculture")

    assert output.shared_memory["consensus"]["agreements"]
    assert output.shared_memory["consensus"]["conflicts"]
    assert output.shared_memory["consensus"]["optimized_project"]
    assert output.shared_memory["consensus"]["innovation_advice"]
    assert output.shared_memory["consensus"]["metrics"]
    assert output.shared_memory["consensus"]["executive_recommendation"]
    assert len(output.improvement_metrics) == 5
    assert output.executive_recommendation.decision in {
        "Go",
        "Go with Improvements",
        "Prototype First",
        "Research More",
        "Pivot",
        "Do Not Proceed",
    }
