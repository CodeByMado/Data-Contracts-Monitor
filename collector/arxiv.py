"""arXiv collection through its public Atom API."""

from __future__ import annotations

import hashlib
import logging
import time
from datetime import datetime, timezone
from typing import Any

import feedparser
import requests

LOGGER = logging.getLogger(__name__)
SEARCH_URL = "http://export.arxiv.org/api/query"
USER_AGENT = "data-contracts-monitor-collector/0.1"
UTC = timezone.utc


def _utc_now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(UTC)


def _as_utc_string(value: str | None) -> str | None:
    parsed = _parse_datetime(value)
    return parsed.replace(microsecond=0).isoformat().replace("+00:00", "Z") if parsed else None


def _stable_id(url: str) -> str:
    return hashlib.sha256(f"arxiv:{url}".encode("utf-8")).hexdigest()


def _pdf_url(entry: dict[str, Any]) -> str | None:
    for link in entry.get("links", []):
        if link.get("type") == "application/pdf":
            return link.get("href")
    return None


def _authors(entry: dict[str, Any]) -> str | None:
    authors = [author.get("name", "") for author in entry.get("authors", [])]
    if authors:
        return ", ".join(author for author in authors if author) or None
    return entry.get("author")


def collect_arxiv(search_terms: list[str], since: datetime | None = None) -> list[dict[str, Any]]:
    """Search arXiv once per configured term without post-filtering results."""
    collected_at = _utc_now()
    items: list[dict[str, Any]] = []

    for index, term in enumerate(search_terms):
        if index:
            time.sleep(3)
        try:
            response = requests.get(
                SEARCH_URL,
                params={"search_query": f'all:"{term}"', "start": 0, "max_results": 50, "sortBy": "submittedDate", "sortOrder": "descending"},
                headers={"User-Agent": USER_AGENT},
                timeout=20,
            )
            response.raise_for_status()
            feed = feedparser.parse(response.content)
            if feed.get("bozo"):
                raise ValueError("invalid arXiv feed")
            for entry in feed.get("entries", []):
                published_at = _as_utc_string(entry.get("published"))
                published = _parse_datetime(published_at)
                if since and (published is None or published < since):
                    continue
                url = entry.get("id", "")
                if not url:
                    continue
                arxiv_id = url.rstrip("/").rsplit("/", 1)[-1]
                items.append(
                    {
                        "id": _stable_id(url),
                        "source_type": "arxiv",
                        "source_name": "arXiv",
                        "tool": None,
                        "title": entry.get("title", ""),
                        "url": url,
                        "published_at": published_at,
                        "collected_at": collected_at,
                        "author": _authors(entry),
                        "text": entry.get("summary", ""),
                        "extra": {
                            "arxiv_id": arxiv_id,
                            "categories": [tag.get("term") for tag in entry.get("tags", []) if tag.get("term")],
                            "pdf_url": _pdf_url(entry),
                        },
                    }
                )
        except (requests.RequestException, ValueError, TypeError, KeyError):
            LOGGER.warning("Could not search arXiv for %s", term)
    return items
