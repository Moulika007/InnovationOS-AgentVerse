"""GitHub repository search service."""

from agents.discovery.config import DiscoverySettings
from agents.discovery.schema import RawSearchResult
from agents.discovery.services.search_utils import encode_query, get_json


class GitHubService:
    """Search GitHub repositories."""

    source_type = "github"

    def __init__(self, settings: DiscoverySettings) -> None:
        self.settings = settings

    def search(self, query: str) -> list[RawSearchResult]:
        headers = {"Accept": "application/vnd.github+json"}
        if self.settings.github_token:
            headers["Authorization"] = f"Bearer {self.settings.github_token}"
        url = (
            "https://api.github.com/search/repositories"
            f"?q={encode_query(query)}&sort=stars&order=desc&per_page={self.settings.max_results_per_source}"
        )
        data = get_json(url, headers=headers, timeout=self.settings.request_timeout_seconds)
        return [
            RawSearchResult(
                source_type="github",
                title=item.get("full_name") or item.get("name") or "GitHub repository",
                description=item.get("description") or "",
                url=item.get("html_url"),
                metadata={
                    "stars": item.get("stargazers_count"),
                    "forks": item.get("forks_count"),
                    "language": item.get("language"),
                    "updated_at": item.get("updated_at"),
                },
            )
            for item in data.get("items", [])
            if item.get("html_url")
        ]

