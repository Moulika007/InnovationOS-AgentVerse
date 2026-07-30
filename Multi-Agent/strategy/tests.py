"""Tests for Strategy Agent core behavior."""

from pathlib import Path

import pytest

from agents.astra.schema import AgentOutput, Claim, Keyword, ProjectMetadata, SharedProjectMemory, Stakeholder, Technology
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
from agents.strategy.validator import StrategyValidationError, validate_request


def astra_output(domain: str, claim_text: str) -> AgentOutput:
    """Build ASTRA fixture."""

    metadata = ProjectMetadata(
        project_title=f"{domain} Strategy Platform",
        domain=domain,
        industry=domain,
        sub_domain=f"{domain} Intelligence",
        business_category="Analytics Product",
        maturity="Idea",
        problem=claim_text,
        proposed_solution="A product that turns evidence into execution plans.",
        objectives=["Create an implementation strategy"],
        expected_outputs=["Architecture", "Roadmap", "Tasks"],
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


def run_strategy_for_domain(tmp_path: Path, domain: str):
    """Run previous agents and Strategy for a domain."""

    db_path = tmp_path / "innovation.db"
    DiscoveryDatabase(db_path)
    astra = astra_output(domain, f"{domain} users need secure evidence-backed AI workflow planning.")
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
    request = StrategyRequest(
        astra_output=astra,
        discovery_output=discovery,
        gapfinder_output=gapfinder,
        evolution_output=evolution,
        critic_output=critic,
    )
    output = StrategyService(
        settings=StrategySettings(database_path=db_path, faiss_index_path=tmp_path / "faiss.index")
    ).run(request, f"strategy-{domain.lower()}")
    return output, request


@pytest.mark.parametrize("domain", ["Healthcare", "Education", "Finance", "Agriculture", "Automotive"])
def test_strategy_domains(tmp_path: Path, domain: str) -> None:
    output, _request = run_strategy_for_domain(tmp_path, domain)

    assert output.agent == "STRATEGY"
    assert output.architecture.high_level_architecture
    assert output.architecture.component_architecture
    assert len(output.technology_stack) == 14
    assert len(output.roadmap) == 4
    assert output.development_tasks
    assert output.shared_memory["strategy"]["architecture"]
    assert output.shared_memory["strategy"]["roadmap"]
    assert output.shared_memory["strategy"]["tasks"]
    assert output.shared_memory["strategy"]["deployment"]
    assert output.shared_memory["strategy"]["team"]
    assert output.shared_memory["strategy"]["infrastructure"]
    assert output.shared_memory["strategy"]["cost"]
    assert output.shared_memory["strategy"]["metrics"]
    assert output.confidence > 0


def test_strategy_schema_validation_rejects_incomplete_shared_memory(tmp_path: Path) -> None:
    _output, request = run_strategy_for_domain(tmp_path, "Healthcare")
    request.critic_output.shared_memory.pop("critic", None)

    with pytest.raises(StrategyValidationError):
        validate_request(request, StrategySettings(database_path=tmp_path / "innovation.db", faiss_index_path=tmp_path / "faiss.index"))
