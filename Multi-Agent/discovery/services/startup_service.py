"""Startup search service."""

from agents.discovery.config import DiscoverySettings
from agents.discovery.schema import RawSearchResult
from agents.discovery.services.search_utils import duckduckgo_html_search


class StartupService:
    """Search public startup/company pages using DuckDuckGo public HTML results."""

    source_type = "startups"

    def __init__(self, settings: DiscoverySettings) -> None:
        self.settings = settings

    def search(self, query: str) -> list[RawSearchResult]:
        results = duckduckgo_html_search(
            query=f"{query} startup company",
            max_results=self.settings.max_results_per_source,
            timeout=self.settings.request_timeout_seconds,
        )
        return [
            RawSearchResult(
                source_type="startups",
                title=item["title"],
                description=item["description"],
                url=item["url"],
                metadata={"provider": "DuckDuckGo HTML"},
            )
            for item in results
        ]
