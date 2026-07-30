"""Patent search service."""

from agents.discovery.config import DiscoverySettings
from agents.discovery.schema import RawSearchResult
from agents.discovery.services.search_utils import get_json


class PatentsService:
    """Search PatentsView patents."""

    source_type = "patents"

    def __init__(self, settings: DiscoverySettings) -> None:
        self.settings = settings

    def search(self, query: str) -> list[RawSearchResult]:
        if not self.settings.patentsview_api_key:
            return []  # No API key configured; skip silently.
        url = (
            "https://search.patentsview.org/api/v1/patent/"
            f"?q={{\"_text_any\":{{\"patent_title\":\"{query}\"}}}}"
            f"&f=[\"patent_id\",\"patent_title\",\"patent_abstract\",\"patent_date\"]"
            f"&o={{\"per_page\":{self.settings.max_results_per_source}}}"
        )
        data = get_json(
            url,
            headers={"X-Api-Key": self.settings.patentsview_api_key},
            timeout=self.settings.request_timeout_seconds,
        )
        patents = data.get("patents") or data.get("data") or []
        return [
            RawSearchResult(
                source_type="patents",
                title=item.get("patent_title") or "Patent",
                description=item.get("patent_abstract") or "",
                url=f"https://patents.google.com/patent/US{item.get('patent_id')}",
                metadata={"patent_id": item.get("patent_id"), "patent_date": item.get("patent_date")},
            )
            for item in patents
            if item.get("patent_id")
        ]
