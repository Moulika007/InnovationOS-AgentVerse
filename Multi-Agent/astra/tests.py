"""Pytest tests for ASTRA."""

from fastapi.testclient import TestClient

from app import app
from agents.astra.config import AstraSettings
from agents.astra.schema import AstraRequest
from agents.astra.service import AstraService, DeterministicAstraAnalyzer


def run_local(payload: dict) -> dict:
    service = AstraService(DeterministicAstraAnalyzer(), AstraSettings(llm_provider="deterministic"))
    output, _ = service.run(AstraRequest.model_validate(payload), "test-request")
    return output.model_dump()


def assert_valid_astra_output(data: dict) -> None:
    memory = data["shared_memory"]
    assert data["agent"] == "ASTRA"
    assert memory["claims"]
    assert memory["keywords"]
    assert "metadata" in memory
    assert "summary" in memory
    assert "missing_information" in memory
    assert 0 <= memory["confidence"] <= 1


def test_healthcare_project() -> None:
    data = run_local(
        {
            "project_title": "Disease Prediction AI",
            "problem_statement": "Clinicians need earlier disease risk prediction from patient symptoms and history.",
            "features": ["Risk prediction report", "Patient triage dashboard"],
            "target_users": ["Clinicians", "Patients"],
            "goals": ["Improve early diagnosis"],
            "tech_stack_hint": ["Python", "FastAPI"],
        }
    )
    assert_valid_astra_output(data)
    assert data["shared_memory"]["metadata"]["domain"] == "Healthcare"


def test_education_project() -> None:
    data = run_local(
        {
            "project_title": "Adaptive Learning Coach",
            "problem_statement": "Students struggle to know which concepts to revise before exams.",
            "features": ["Personalized learning plan", "Progress analytics"],
            "target_users": ["Students", "Teachers"],
            "goals": ["Improve learning outcomes"],
        }
    )
    assert_valid_astra_output(data)
    assert data["shared_memory"]["users"]


def test_automotive_project() -> None:
    data = run_local(
        {
            "project_title": "Fleet Driver Safety",
            "problem_statement": "Fleet operators need to identify risky driver behavior before accidents happen.",
            "features": ["Driver risk dashboard", "Vehicle event analysis"],
            "target_users": ["Fleet Operators"],
            "goals": ["Reduce accident risk"],
            "tech_stack_hint": ["IoT"],
        }
    )
    assert_valid_astra_output(data)
    assert data["shared_memory"]["metadata"]["industry"] == "Mobility"


def test_finance_project() -> None:
    data = run_local(
        {
            "project_title": "Payment Fraud Monitor",
            "problem_statement": "Banks need to detect suspicious payment patterns quickly.",
            "features": ["Fraud alert dashboard", "Transaction risk analysis"],
            "target_users": ["Bank Analysts"],
            "goals": ["Reduce payment fraud"],
            "tech_stack_hint": ["PostgreSQL"],
        }
    )
    assert_valid_astra_output(data)
    assert data["shared_memory"]["metadata"]["domain"] == "Finance"


def test_agriculture_project() -> None:
    data = run_local(
        {
            "project_title": "Crop Health Advisor",
            "problem_statement": "Farmers need timely crop disease and soil condition insights.",
            "features": ["Crop monitoring report", "Soil analytics"],
            "target_users": ["Farmers"],
            "goals": ["Improve harvest planning"],
        }
    )
    assert_valid_astra_output(data)
    assert data["shared_memory"]["metadata"]["domain"] == "Agriculture"


def test_fastapi_endpoint_returns_json() -> None:
    client = TestClient(app)
    response = client.post(
        "/api/agents/astra/run",
        json={
            "project_title": "InnovationOS AI",
            "problem_statement": "Students spend hours searching patents, papers and GitHub before judging idea uniqueness.",
            "features": ["Structured project memory", "Innovation report"],
            "target_users": ["Students", "Researchers", "Startups"],
            "goals": ["Reduce research time"],
            "tech_stack_hint": ["FastAPI", "LangChain"],
        },
    )
    assert response.status_code == 200
    assert_valid_astra_output(response.json())

