"""Hackathon project search service."""

from agents.discovery.config import DiscoverySettings
from agents.discovery.schema import RawSearchResult
from agents.discovery.services.search_utils import duckduckgo_html_search


class HackathonService:
    """Search public hackathon project pages using DuckDuckGo public HTML results."""

    source_type = "hackathon"

    def __init__(self, settings: DiscoverySettings) -> None:
        self.settings = settings

    def search(self, query: str) -> list[RawSearchResult]:
        hackathon_query = f"{query} site:devpost.com OR site:hackster.io"
        results = duckduckgo_html_search(
            query=hackathon_query,
            max_results=self.settings.max_results_per_source,
            timeout=self.settings.request_timeout_seconds,
        )
        return [
            RawSearchResult(
                source_type="hackathon",
                title=item["title"],
                description=item["description"],
                url=item["url"],
                metadata={"provider": "DuckDuckGo HTML"},
            )
            for item in results
        ]
