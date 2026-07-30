"""
InnovationOS AI – Single Agent Mode
====================================
Runs the full 8-agent innovation pipeline in a single script using the
FastAPI workflow endpoint.

Pipeline order:
  ASTRA → Discovery → GapFinder → Evolution → Critic → Strategy → Consensus → ReportForge

Usage:
------
  pip install requests
  python innovationos_single_agent.py

Environment Variables:
----------------------
  API_BASE_URL   Base URL of the running InnovationOS AI server (default: http://localhost:8020)

Example Input (edit IDEA below):
---------------------------------
  project_title      : Your project name
  problem_statement  : What problem does it solve?
  features           : List of key features
  target_users       : Who will use it?
  goals              : What are the success goals?
  tech_stack_hint    : Preferred technologies
"""

import os
import json
import requests

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8020")
WORKFLOW_ENDPOINT = f"{API_BASE_URL}/api/workflow/run"

# ── Edit your idea here ────────────────────────────────────────────────────────
IDEA = {
    "project_title": "InnovationOS AI",
    "problem_statement": (
        "Students and researchers spend hours manually searching patents, papers, "
        "and GitHub repositories before knowing whether their idea is truly unique."
    ),
    "features": [
        "Multi-Agent Pipeline",
        "Innovation Gap Analysis",
        "Automated Evidence Discovery",
        "Product Evolution Engine",
        "Risk & Critic Review",
        "Strategy Planning",
        "Executive Consensus",
        "Innovation Audit Report",
    ],
    "target_users": ["Students", "Researchers", "Startups", "Product Managers"],
    "goals": [
        "Reduce idea validation time from days to minutes",
        "Surface real evidence from 12+ external sources",
        "Generate investor-ready innovation reports",
    ],
    "tech_stack_hint": ["FastAPI", "LangChain", "LangGraph", "SQLite", "FAISS", "Next.js"],
}
# ──────────────────────────────────────────────────────────────────────────────


def run_pipeline(idea: dict) -> dict:
    """POST the idea to the workflow endpoint and return the full result."""
    print(f"\n🚀  Sending idea to InnovationOS AI pipeline at {WORKFLOW_ENDPOINT}\n")
    response = requests.post(WORKFLOW_ENDPOINT, json=idea, timeout=300)
    response.raise_for_status()
    return response.json()


def print_summary(result: dict) -> None:
    """Print a human-readable summary of the pipeline result."""
    print("=" * 60)
    print("✅  Pipeline Complete")
    print("=" * 60)
    print(f"Execution order : {result.get('execution_order', [])}")
    print(f"Execution time  : {result.get('execution_time_seconds', 'N/A')} seconds")

    warnings = result.get("warnings", [])
    if warnings:
        print(f"\n⚠️   Warnings ({len(warnings)}):")
        for w in warnings:
            print(f"    - {w}")

    errors = result.get("errors", [])
    if errors:
        print(f"\n❌  Errors ({len(errors)}):")
        for e in errors:
            print(f"    - {e}")

    print("\n📄  Full result saved to: pipeline_result.json")


def main():
    result = run_pipeline(IDEA)

    # Save full JSON output
    with open("pipeline_result.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print_summary(result)


if __name__ == "__main__":
    main()
