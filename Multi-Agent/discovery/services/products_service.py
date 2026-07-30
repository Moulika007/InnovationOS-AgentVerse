"""Product search service."""

from agents.discovery.config import DiscoverySettings
from agents.discovery.schema import RawSearchResult
from agents.discovery.services.search_utils import duckduckgo_html_search


class ProductsService:
    """Search existing products using DuckDuckGo's public HTML results."""

    source_type = "products"

    def __init__(self, settings: DiscoverySettings) -> None:
        self.settings = settings

    def search(self, query: str) -> list[RawSearchResult]:
        results = duckduckgo_html_search(
            query=f"{query} product software startup",
            max_results=self.settings.max_results_per_source,
            timeout=self.settings.request_timeout_seconds,
        )
        return [
            RawSearchResult(
                source_type="products",
                title=item["title"],
                description=item["description"],
                url=item["url"],
                metadata={"provider": "DuckDuckGo HTML"},
            )
            for item in results
        ]
