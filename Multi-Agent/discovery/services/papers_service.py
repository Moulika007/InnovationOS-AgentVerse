"""Research paper search services."""

import xml.etree.ElementTree as ET

import httpx

from agents.discovery.config import DiscoverySettings
from agents.discovery.schema import RawSearchResult
from agents.discovery.services.search_utils import encode_query, get_json


class PapersService:
    """Search Semantic Scholar and arXiv."""

    source_type = "papers"

    def __init__(self, settings: DiscoverySettings) -> None:
        self.settings = settings

    def search(self, query: str) -> list[RawSearchResult]:
        results = []
        for search_fn in (self._semantic_scholar, self._arxiv, self._openalex, self._crossref):
            try:
                results.extend(search_fn(query))
            except Exception:
                pass
        return results[: self.settings.max_results_per_source]

    def _semantic_scholar(self, query: str) -> list[RawSearchResult]:
        url = (
            "https://api.semanticscholar.org/graph/v1/paper/search"
            f"?query={encode_query(query)}&limit={self.settings.max_results_per_source}"
            "&fields=title,abstract,url,year,authors,citationCount"
        )
        data = get_json(url, timeout=self.settings.request_timeout_seconds)
        results = []
        for item in data.get("data", []):
            paper_url = item.get("url")
            if not paper_url:
                continue
            results.append(
                RawSearchResult(
                    source_type="papers",
                    title=item.get("title") or "Research paper",
                    description=item.get("abstract") or "",
                    url=paper_url,
                    metadata={
                        "year": item.get("year"),
                        "citation_count": item.get("citationCount"),
                        "authors": [author.get("name") for author in item.get("authors", [])],
                        "provider": "Semantic Scholar",
                    },
                )
            )
        return results

    def _openalex(self, query: str) -> list[RawSearchResult]:
        mailto = f"&mailto={encode_query(self.settings.contact_email)}" if self.settings.contact_email else ""
        url = f"https://api.openalex.org/works?search={encode_query(query)}&per-page={self.settings.max_results_per_source}{mailto}"
        data = get_json(url, timeout=self.settings.request_timeout_seconds)
        results = []
        for item in data.get("results", []):
            result_url = item.get("doi") or item.get("id")
            if not result_url:
                continue
            results.append(
                RawSearchResult(
                    source_type="papers",
                    title=item.get("display_name") or "OpenAlex work",
                    description=item.get("abstract_inverted_index") and "OpenAlex abstract metadata available." or "",
                    url=result_url,
                    metadata={
                        "provider": "OpenAlex",
                        "publication_year": item.get("publication_year"),
                        "cited_by_count": item.get("cited_by_count"),
                    },
                )
            )
        return results

    def _crossref(self, query: str) -> list[RawSearchResult]:
        mailto = f"&mailto={encode_query(self.settings.contact_email)}" if self.settings.contact_email else ""
        url = f"https://api.crossref.org/works?query.bibliographic={encode_query(query)}&rows={self.settings.max_results_per_source}{mailto}"
        data = get_json(url, timeout=self.settings.request_timeout_seconds)
        results = []
        for item in data.get("message", {}).get("items", []):
            title = item.get("title", ["Crossref work"])[0]
            result_url = item.get("URL") or (f"https://doi.org/{item.get('DOI')}" if item.get("DOI") else None)
            if not result_url:
                continue
            results.append(
                RawSearchResult(
                    source_type="papers",
                    title=title,
                    description=item.get("abstract") or "",
                    url=result_url,
                    metadata={
                        "provider": "Crossref",
                        "published": item.get("published-print") or item.get("published-online"),
                        "publisher": item.get("publisher"),
                    },
                )
            )
        return results

    def _arxiv(self, query: str) -> list[RawSearchResult]:
        url = (
            "https://export.arxiv.org/api/query"
            f"?search_query=all:{encode_query(query)}&start=0&max_results={self.settings.max_results_per_source}"
        )
        response = httpx.get(url, timeout=self.settings.request_timeout_seconds)
        response.raise_for_status()
        root = ET.fromstring(response.text)
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        results = []
        for entry in root.findall("atom:entry", ns):
            title = (entry.findtext("atom:title", default="", namespaces=ns) or "").strip()
            summary = (entry.findtext("atom:summary", default="", namespaces=ns) or "").strip()
            link = entry.findtext("atom:id", default="", namespaces=ns)
            if link:
                results.append(
                    RawSearchResult(
                        source_type="papers",
                        title=title or "arXiv paper",
                        description=summary,
                        url=link,
                        metadata={"provider": "arXiv"},
                    )
                )
        return results
