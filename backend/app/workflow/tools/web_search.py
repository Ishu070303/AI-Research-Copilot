"""Web scraping and search helpers used by the researcher node."""
import logging
import concurrent.futures
from typing import Optional
import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

_FETCH_TIMEOUT = 10   # website fetch
_SEARCH_TIMEOUT = 8   # DDG search — fail fast rather than block for 15s
_MAX_SEARCHES = 4     # cap concurrent searches to avoid rate-limiting


def fetch_website(url: str) -> str:
    """Fetch and extract readable text from a URL."""
    try:
        resp = requests.get(url, headers=_HEADERS, timeout=_FETCH_TIMEOUT, allow_redirects=True)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        text = soup.get_text(separator="\n")
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        return "\n".join(lines)[:8000]
    except requests.exceptions.RequestException as exc:
        logger.warning("Failed to fetch %s: %s", url, exc)
        return f"[fetch_error: {exc}]"


def build_search_query(company_name: str, focus_area: str) -> str:
    """Construct a targeted search query string."""
    return f"{company_name} {focus_area}"


def fetch_duckduckgo_results(query: str, max_results: int = 4) -> str:
    """Scrape DuckDuckGo HTML search results (no API key required).

    Returns a newline-joined string of result snippets, or an error marker
    so the researcher can continue gracefully on timeout/block.
    """
    try:
        search_url = "https://html.duckduckgo.com/html/"
        params = {"q": query, "kl": "us-en"}
        resp = requests.post(
            search_url, data=params, headers=_HEADERS, timeout=_SEARCH_TIMEOUT
        )
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        results = []
        for result in soup.select(".result__body")[:max_results]:
            title_el = result.select_one(".result__title")
            snippet_el = result.select_one(".result__snippet")
            title = title_el.get_text(strip=True) if title_el else ""
            snippet = snippet_el.get_text(strip=True) if snippet_el else ""
            if title or snippet:
                results.append(f"• {title}: {snippet}")
        return "\n".join(results) if results else "[no_results]"
    except requests.exceptions.Timeout:
        logger.warning("DDG search timed out for '%s'", query)
        return "[search_timeout]"
    except requests.exceptions.RequestException as exc:
        logger.warning("DDG search failed for '%s': %s", query, exc)
        return f"[search_error: {exc}]"


def parallel_search(company_name: str, focus_areas: list[str]) -> list[dict]:
    """Run up to _MAX_SEARCHES DDG searches concurrently to minimise total wait time.

    Returns list of {focus_area, source, content} dicts.
    """
    # Only search the top N most important focus areas to avoid rate-limit cascades
    areas_to_search = focus_areas[:_MAX_SEARCHES]

    def _search(focus_area: str) -> dict:
        query = build_search_query(company_name, focus_area)
        logger.info("[researcher] Searching: %s", query)
        content = fetch_duckduckgo_results(query, max_results=4)
        return {
            "focus_area": focus_area,
            "source": f"web_search:{query}",
            "content": content,
        }

    results = []
    # ThreadPoolExecutor lets all searches run in parallel; total wait ≈ single search timeout
    with concurrent.futures.ThreadPoolExecutor(max_workers=_MAX_SEARCHES) as executor:
        futures = {executor.submit(_search, area): area for area in areas_to_search}
        for future in concurrent.futures.as_completed(futures, timeout=_SEARCH_TIMEOUT + 2):
            try:
                results.append(future.result())
            except Exception as exc:
                area = futures[future]
                logger.warning("Search failed for '%s': %s", area, exc)
                results.append({
                    "focus_area": area,
                    "source": f"web_search:{area}",
                    "content": "[search_error]",
                })

    return results
