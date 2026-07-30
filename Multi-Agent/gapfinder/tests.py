"""Tests for GapFinder Agent core behavior."""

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
from agents.gapfinder.config import GapFinderSettings
from agents.gapfinder.service import GapFinderService


def astra_output(domain: str, claim_text: str) -> AgentOutput:
    metadata = ProjectMetadata(
        project_title=f"{domain} Opportunity Platform",
        domain=domain,
        industry=domain,
        sub_domain=f"{domain} Intelligence",
        business_category="Analytics Product",
        maturity="Idea",
        problem=claim_text,
        proposed_solution="A deterministic opportunity intelligence workflow.",
        objectives=["Find underserved opportunities"],
        expected_outputs=["Opportunity analysis"],
    )
    memory = SharedProjectMemory(
        metadata=metadata,
        keywords=[Keyword(term=domain, category="domain", relevance=0.8), Keyword(term="AI", category="technical", relevance=0.8)],
        claims=[Claim(id="CLM-001", text=claim_text, source_field="problem_statement", verifiability="Discovery evidence")],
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
            title=f"{domain} workflow dashboard",
            description="A product with partial workflow support but no clear target segment or advanced AI method.",
            url=f"https://example.com/{domain.lower()}/product",
            similarity_score=0.62,
            retrieved_at="2026-07-29T00:00:00+00:00",
            embedding_id=f"emb-{domain.lower()}-1",
            metadata={"category": "dashboard"},
        ),
        EvidenceItem(
            claim_id=claim.id,
            source_type="github",
            title=f"{domain} analytics repository",
            description="Open source analytics prototype.",
            url=f"https://github.com/example/{domain.lower()}-analytics",
            similarity_score=0.41,
            retrieved_at="2026-07-29T00:00:00+00:00",
            embedding_id=f"emb-{domain.lower()}-2",
            metadata={"stars": 12},
        ),
    ]
    return DiscoveryOutput(
        request_id=f"discovery-{domain.lower()}",
        astra_request_id=astra.request_id,
        collections=[EvidenceCollection(claim=claim, query=claim.text, evidence=evidence, metadata=[])],
    )


def run_gapfinder_for_domain(tmp_path: Path, domain: str) -> None:
    db_path = tmp_path / "innovation.db"
    DiscoveryDatabase(db_path)
    settings = GapFinderSettings(database_path=db_path, faiss_index_path=tmp_path / "faiss.index")
    astra = astra_output(domain, f"{domain} users need better offline AI opportunity detection.")
    discovery = discovery_output(astra, domain)
    service = GapFinderService(settings=settings)

    output = service.run(
        request=service_request(astra, discovery),
        request_id=f"gapfinder-{domain.lower()}",
    )

    assert output.agent == "GAPFINDER"
    assert output.coverage_analysis
    assert output.opportunity_scores
    assert output.opportunity_scores[0].score >= 0
    assert output.opportunity_statements
    assert output.shared_memory["gapfinder"]["coverage"]
    assert output.shared_memory["gapfinder"]["opportunities"]
    assert output.shared_memory["gapfinder"]["scores"]
    assert output.shared_memory["gapfinder"]["priority"]
    assert output.shared_memory["gapfinder"]["confidence"] > 0
    assert db_path.exists()


def service_request(astra: AgentOutput, discovery: DiscoveryOutput):
    from agents.gapfinder.schema import GapFinderRequest

    return GapFinderRequest(astra_output=astra, discovery_output=discovery)


def test_healthcare_gapfinder(tmp_path: Path) -> None:
    run_gapfinder_for_domain(tmp_path, "Healthcare")


def test_education_gapfinder(tmp_path: Path) -> None:
    run_gapfinder_for_domain(tmp_path, "Education")


def test_finance_gapfinder(tmp_path: Path) -> None:
    run_gapfinder_for_domain(tmp_path, "Finance")


def test_agriculture_gapfinder(tmp_path: Path) -> None:
    run_gapfinder_for_domain(tmp_path, "Agriculture")


def test_automotive_gapfinder(tmp_path: Path) -> None:
    run_gapfinder_for_domain(tmp_path, "Automotive")


def test_gapfinder_handles_empty_discovery_evidence(tmp_path: Path) -> None:
    db_path = tmp_path / "innovation.db"
    DiscoveryDatabase(db_path)
    settings = GapFinderSettings(database_path=db_path, faiss_index_path=tmp_path / "faiss.index")
    astra = astra_output("Education", "Education users need better offline AI opportunity detection.")
    claim = astra.shared_memory.claims[0]
    discovery = DiscoveryOutput(
        request_id="discovery-empty",
        astra_request_id=astra.request_id,
        collections=[EvidenceCollection(claim=claim, query=claim.text, evidence=[], metadata=[])],
    )

    output = GapFinderService(settings=settings).run(
        request=service_request(astra, discovery),
        request_id="gapfinder-empty",
    )

    assert output.coverage_analysis[0].status == "Missing entirely"
    assert output.opportunities
