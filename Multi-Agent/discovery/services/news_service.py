"""News and technical blog search services."""

from agents.discovery.config import DiscoverySettings
from agents.discovery.schema import RawSearchResult
from agents.discovery.services.search_utils import duckduckgo_html_search, encode_query, get_json


class NewsService:
    """Search GDELT public document API for news articles."""

    source_type = "news"

    def __init__(self, settings: DiscoverySettings) -> None:
        self.settings = settings

    def search(self, query: str) -> list[RawSearchResult]:
        url = (
            "https://api.gdeltproject.org/api/v2/doc/doc"
            f"?query={encode_query(query)}&mode=artlist&format=json&maxrecords={self.settings.max_results_per_source}"
        )
        data = get_json(url, timeout=self.settings.request_timeout_seconds)
        return [
            RawSearchResult(
                source_type="news",
                title=item.get("title") or "News article",
                description=item.get("seendate") or "",
                url=item.get("url"),
                metadata={"provider": "GDELT", "domain": item.get("domain"), "language": item.get("language")},
            )
            for item in data.get("articles", [])
            if item.get("url")
        ]


class TechnicalBlogsService:
    """Search technical blogs through DuckDuckGo public HTML results."""

    source_type = "technical_blogs"

    def __init__(self, settings: DiscoverySettings) -> None:
        self.settings = settings

    def search(self, query: str) -> list[RawSearchResult]:
        results = duckduckgo_html_search(
            query=f"{query} technical blog engineering",
            max_results=self.settings.max_results_per_source,
            timeout=self.settings.request_timeout_seconds,
        )
        return [
            RawSearchResult(
                source_type="technical_blogs",
                title=item["title"],
                description=item["description"],
                url=item["url"],
                metadata={"provider": "DuckDuckGo HTML"},
            )
            for item in results
        ]
