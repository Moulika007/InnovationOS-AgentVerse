"""Tests for Critic Agent core behavior."""

from pathlib import Path

from agents.astra.schema import (
    AgentOutput,
    Claim,
    Keyword,
    ProjectMetadata,
    SharedProjectMemory,
    Stakeholder,
    Technology,
)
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


def astra_output(domain: str, claim_text: str) -> AgentOutput:
    metadata = ProjectMetadata(
        project_title=f"{domain} Critic Platform",
        domain=domain,
        industry=domain,
        sub_domain=f"{domain} Intelligence",
        business_category="Analytics Product",
        maturity="Idea",
        problem=claim_text,
        proposed_solution="A product that evolves evidence-backed workflows.",
        objectives=["Validate technical and business risks"],
        expected_outputs=["Risk review"],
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


def run_critic_for_domain(tmp_path: Path, domain: str) -> None:
    db_path = tmp_path / "innovation.db"
    DiscoveryDatabase(db_path)
    astra = astra_output(domain, f"{domain} users need secure evidence-backed AI workflow validation.")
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
    output = CriticService(
        settings=CriticSettings(database_path=db_path, faiss_index_path=tmp_path / "faiss.index")
    ).run(
        CriticRequest(
            astra_output=astra,
            discovery_output=discovery,
            gapfinder_output=gapfinder,
            evolution_output=evolution,
        ),
        f"critic-{domain.lower()}",
    )

    assert output.agent == "CRITIC"
    assert output.technical_risks or output.implementation_risks
    assert output.security_risks
    assert output.mitigation_strategies
    assert len(output.readiness_scores) == 4
    assert output.shared_memory["critic"]["risks"]
    assert output.shared_memory["critic"]["mitigations"]
    assert output.shared_memory["critic"]["scores"]
    assert output.confidence > 0


def test_healthcare_critic(tmp_path: Path) -> None:
    run_critic_for_domain(tmp_path, "Healthcare")


def test_education_critic(tmp_path: Path) -> None:
    run_critic_for_domain(tmp_path, "Education")


def test_finance_critic(tmp_path: Path) -> None:
    run_critic_for_domain(tmp_path, "Finance")


def test_agriculture_critic(tmp_path: Path) -> None:
    run_critic_for_domain(tmp_path, "Agriculture")


def test_automotive_critic(tmp_path: Path) -> None:
    run_critic_for_domain(tmp_path, "Automotive")
