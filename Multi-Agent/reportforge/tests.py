"""Tests for ReportForge service wiring."""

from agents.reportforge.config import ReportForgeSettings
from agents.reportforge.service import ReportForgeService


def test_reportforge_service_builds(tmp_path):
    service = ReportForgeService(ReportForgeSettings(database_path=tmp_path / "innovation.db"))

    assert service.settings.database_path.name == "innovation.db"
