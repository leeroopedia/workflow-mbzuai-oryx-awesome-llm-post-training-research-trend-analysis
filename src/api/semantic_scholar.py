"""
Semantic Scholar API client for querying publication counts.

Provides a rate-limit-aware client that queries the Semantic Scholar Graph API
to retrieve the total number of papers matching a given query for a specific year.
"""

import logging
import time
from typing import Optional

import requests

logger = logging.getLogger(__name__)


class SemanticScholarClient:
    """Client for the Semantic Scholar paper search API.

    Args:
        base_url: API endpoint URL.
        user_agent: User-Agent header value for polite identification.
        request_delay: Seconds to wait between consecutive requests.
        rate_limit_delay: Seconds to wait when rate-limited (HTTP 429).
        max_retries: Maximum retry attempts on rate-limit responses.
    """

    def __init__(
        self,
        base_url: str = "https://api.semanticscholar.org/graph/v1/paper/search",
        user_agent: str = "ResearchTrendAnalysis/1.0 (mailto:user@example.com)",
        request_delay: float = 1.0,
        rate_limit_delay: int = 10,
        max_retries: int = 10,
    ) -> None:
        self.base_url = base_url
        self.headers = {"User-Agent": user_agent}
        self.request_delay = request_delay
        self.rate_limit_delay = rate_limit_delay
        self.max_retries = max_retries

    def get_paper_count(self, query: str, year: int) -> int:
        """Get the number of papers for a query in a given year.

        Args:
            query: Research keyword to search for.
            year: Publication year filter.

        Returns:
            Total number of matching papers, or 0 on failure.
        """
        params = {
            "query": query,
            "year": str(year),
            "limit": "1",
            "fields": "year",
        }

        for attempt in range(self.max_retries):
            try:
                response = requests.get(
                    self.base_url, params=params, headers=self.headers
                )
                if response.status_code == 200:
                    data = response.json()
                    return data.get("total", 0)
                elif response.status_code == 429:
                    logger.warning(
                        "Rate limit hit for year=%d query='%s' (attempt %d/%d). "
                        "Retrying in %ds...",
                        year, query, attempt + 1, self.max_retries,
                        self.rate_limit_delay,
                    )
                    time.sleep(self.rate_limit_delay)
                else:
                    logger.error(
                        "HTTP %d for year=%d query='%s'",
                        response.status_code, year, query,
                    )
                    return 0
            except requests.RequestException as exc:
                logger.error(
                    "Request failed for year=%d query='%s': %s", year, query, exc
                )
                return 0

        logger.warning(
            "All %d retries exhausted for year=%d query='%s'",
            self.max_retries, year, query,
        )
        return 0

    def wait(self) -> None:
        """Sleep for the configured request delay (polite throttling)."""
        time.sleep(self.request_delay)
