"""Government project search service."""

from agents.discovery.config import DiscoverySettings
from agents.discovery.schema import RawSearchResult
from agents.discovery.services.search_utils import encode_query, get_json


class GovernmentService:
    """Search public government datasets and project pages through Data.gov CKAN."""

    source_type = "government"

    def __init__(self, settings: DiscoverySettings) -> None:
        self.settings = settings

    def search(self, query: str) -> list[RawSearchResult]:
        url = f"https://catalog.data.gov/api/3/action/package_search?q={encode_query(query)}&rows={self.settings.max_results_per_source}"
        data = get_json(url, timeout=self.settings.request_timeout_seconds)
        results = data.get("result", {}).get("results", [])
        return [
            RawSearchResult(
                source_type="government",
                title=item.get("title") or "Government dataset",
                description=item.get("notes") or "",
                url=item.get("url") or f"https://catalog.data.gov/dataset/{item.get('name')}",
                metadata={"provider": "Data.gov", "organization": item.get("organization")},
            )
            for item in results
            if item.get("url") or item.get("name")
        ]
