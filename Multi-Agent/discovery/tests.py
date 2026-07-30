"""Tests for Discovery Agent core behavior."""

from pathlib import Path

import numpy as np

from agents.astra.schema import (
    AgentOutput,
    Claim,
    Keyword,
    ProjectMetadata,
    SharedProjectMemory,
    Stakeholder,
    Technology,
)
from agents.discovery.config import DiscoverySettings
from agents.discovery.schema import RawSearchResult
from agents.discovery.service import DiscoveryService
from agents.discovery.services.cache import DiscoveryDatabase


class FakeEmbeddingService:
    def __init__(self) -> None:
        self.added = 0

    def embed(self, text: str) -> np.ndarray:
        value = (sum(ord(char) for char in text) % 100) / 100
        return np.asarray([value, 1 - value, 0.5], dtype="float32")

    def add(self, vectors: list[np.ndarray]) -> None:
        self.added += len(vectors)


class FakeProvider:
    source_type = "github"

    def search(self, query: str) -> list[RawSearchResult]:
        return [
            RawSearchResult(
                source_type="github",
                title="real/example-project",
                description="A public repository related to the claim.",
                url="https://github.com/example/project",
                metadata={"stars": 10},
            )
        ]


def astra_output(domain: str, claim_text: str) -> AgentOutput:
    metadata = ProjectMetadata(
        project_title=f"{domain} Project",
        domain=domain,
        industry=domain,
        sub_domain=f"{domain} Intelligence",
        business_category="Software Product",
        maturity="Idea",
        problem=claim_text,
        proposed_solution="A software solution.",
        objectives=["Discover evidence"],
        expected_outputs=["Evidence report"],
    )
    memory = SharedProjectMemory(
        metadata=metadata,
        keywords=[Keyword(term=domain, category="domain", relevance=0.8), Keyword(term="AI", category="technical", relevance=0.8)],
        claims=[Claim(id="CLM-001", text=claim_text, source_field="problem_statement", verifiability="External evidence")],
        technologies=[Technology(name="Python", category="Programming Language", explicit=True, evidence="test")],
        users=[Stakeholder(name="Users", role="target_user", description="Test users")],
        summary="Test summary.",
        missing_information=[],
        confidence=0.8,
    )
    return AgentOutput(request_id="astra-test", shared_memory=memory)


def run_discovery_for_domain(tmp_path: Path, domain: str) -> None:
    settings = DiscoverySettings(
        database_path=tmp_path / "innovation.db",
        faiss_index_path=tmp_path / "faiss.index",
    )
    embedding = FakeEmbeddingService()
    service = DiscoveryService(
        settings=settings,
        database=DiscoveryDatabase(settings.database_path),
        embedding_service=embedding,
        providers=[FakeProvider()],
    )
    output = service.run(astra_output(domain, f"{domain} users need better evidence discovery."), "discovery-test")
    assert output.agent == "DISCOVERY"
    assert output.collections
    assert output.collections[0].evidence
    item = output.collections[0].evidence[0]
    assert item.similarity_score >= 0
    assert str(item.url).startswith("https://github.com/")
    assert embedding.added == 1
    assert settings.database_path.exists()


def test_healthcare_discovery(tmp_path: Path) -> None:
    run_discovery_for_domain(tmp_path, "Healthcare")


def test_education_discovery(tmp_path: Path) -> None:
    run_discovery_for_domain(tmp_path, "Education")


def test_finance_discovery(tmp_path: Path) -> None:
    run_discovery_for_domain(tmp_path, "Finance")


def test_agriculture_discovery(tmp_path: Path) -> None:
    run_discovery_for_domain(tmp_path, "Agriculture")


def test_automotive_discovery(tmp_path: Path) -> None:
    run_discovery_for_domain(tmp_path, "Automotive")

