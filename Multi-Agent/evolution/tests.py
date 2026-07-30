"""Tests for Evolution Agent core behavior."""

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
        project_title=f"{domain} Evolution Platform",
        domain=domain,
        industry=domain,
        sub_domain=f"{domain} Intelligence",
        business_category="Analytics Product",
        maturity="Idea",
        problem=claim_text,
        proposed_solution="A structured product that improves decisions from collected evidence.",
        objectives=["Evolve the product from validated gaps"],
        expected_outputs=["Evolution roadmap"],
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
            title=f"{domain} decision dashboard",
            description="A partial dashboard implementation with weak evidence traceability.",
            url=f"https://example.com/{domain.lower()}/dashboard",
            similarity_score=0.63,
            retrieved_at="2026-07-29T00:00:00+00:00",
            embedding_id=f"emb-{domain.lower()}-1",
            metadata={"category": "product"},
        ),
        EvidenceItem(
            claim_id=claim.id,
            source_type="papers",
            title=f"{domain} analytics study",
            description="Research describes analytics but does not cover differentiated workflow automation.",
            url=f"https://example.com/{domain.lower()}/paper",
            similarity_score=0.46,
            retrieved_at="2026-07-29T00:00:00+00:00",
            embedding_id=f"emb-{domain.lower()}-2",
            metadata={"year": 2026},
        ),
    ]
    return DiscoveryOutput(
        request_id=f"discovery-{domain.lower()}",
        astra_request_id=astra.request_id,
        collections=[EvidenceCollection(claim=claim, query=claim.text, evidence=evidence, metadata=[])],
    )


def run_evolution_for_domain(tmp_path: Path, domain: str) -> None:
    db_path = tmp_path / "innovation.db"
    DiscoveryDatabase(db_path)
    astra = astra_output(domain, f"{domain} users need evidence-backed AI workflow evolution.")
    discovery = discovery_output(astra, domain)
    gapfinder = GapFinderService(
        settings=GapFinderSettings(database_path=db_path, faiss_index_path=tmp_path / "faiss.index")
    ).run(
        GapFinderRequest(astra_output=astra, discovery_output=discovery),
        f"gapfinder-{domain.lower()}",
    )
    output = EvolutionService(
        settings=EvolutionSettings(database_path=db_path, faiss_index_path=tmp_path / "faiss.index")
    ).run(
        EvolutionRequest(astra_output=astra, discovery_output=discovery, gapfinder_output=gapfinder),
        f"evolution-{domain.lower()}",
    )

    assert output.agent == "EVOLUTION"
    assert len(output.evolution_versions) == 4
    assert output.feature_changes
    assert output.architecture_changes
    assert output.shared_memory["evolution"]["versions"]
    assert output.shared_memory["evolution"]["feature_changes"]
    assert output.shared_memory["evolution"]["architecture_changes"]
    assert output.evolution_score.score >= 0
    assert output.confidence > 0


def test_healthcare_evolution(tmp_path: Path) -> None:
    run_evolution_for_domain(tmp_path, "Healthcare")


def test_education_evolution(tmp_path: Path) -> None:
    run_evolution_for_domain(tmp_path, "Education")


def test_finance_evolution(tmp_path: Path) -> None:
    run_evolution_for_domain(tmp_path, "Finance")


def test_agriculture_evolution(tmp_path: Path) -> None:
    run_evolution_for_domain(tmp_path, "Agriculture")


def test_automotive_evolution(tmp_path: Path) -> None:
    run_evolution_for_domain(tmp_path, "Automotive")
