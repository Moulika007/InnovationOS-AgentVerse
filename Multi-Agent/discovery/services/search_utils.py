"""Shared search utilities."""

import hashlib
import html
import re
from datetime import datetime, timezone
from urllib.parse import parse_qs, quote_plus, unquote, urlparse

import httpx


def utc_now_iso() -> str:
    """Return current UTC time as ISO-8601 string."""

    return datetime.now(timezone.utc).isoformat()


def stable_id(*parts: str) -> str:
    """Return a stable short hash from string parts."""

    digest = hashlib.sha256("||".join(parts).encode("utf-8")).hexdigest()
    return digest[:24]


def encode_query(query: str) -> str:
    """URL encode a query."""

    return quote_plus(query)


def get_json(url: str, *, headers: dict[str, str] | None = None, timeout: float = 10.0) -> dict:
    """GET JSON with a configurable timeout and clear exceptions."""

    response = httpx.get(url, headers=headers, timeout=timeout, follow_redirects=True)
    response.raise_for_status()
    return response.json()


def duckduckgo_html_search(query: str, *, max_results: int, timeout: float) -> list[dict[str, str]]:
    """Search DuckDuckGo public HTML results and return normalized organic links."""

    try:
        response = httpx.get(
            "https://duckduckgo.com/html/",
            params={"q": query},
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
            timeout=timeout,
            follow_redirects=True,
        )
        response.raise_for_status()
    except Exception:
        return []
    rows = re.findall(
        r'<a rel="nofollow" class="result__a" href="(?P<href>.*?)".*?>(?P<title>.*?)</a>.*?'
        r'<a class="result__snippet".*?>(?P<snippet>.*?)</a>',
        response.text,
        flags=re.S,
    )
    results = []
    for href, title, snippet in rows:
        url = _clean_duckduckgo_url(html.unescape(href))
        if not url.startswith("http"):
            continue
        results.append(
            {
                "title": _strip_html(title),
                "description": _strip_html(snippet),
                "url": url,
            }
        )
        if len(results) >= max_results:
            break
    return results


def _clean_duckduckgo_url(url: str) -> str:
    parsed = urlparse(url)
    if "duckduckgo.com" in parsed.netloc and parsed.path.startswith("/l/"):
        uddg = parse_qs(parsed.query).get("uddg", [""])[0]
        return unquote(uddg)
    return url


def _strip_html(value: str) -> str:
    without_tags = re.sub(r"<.*?>", " ", value)
    return " ".join(html.unescape(without_tags).split())
