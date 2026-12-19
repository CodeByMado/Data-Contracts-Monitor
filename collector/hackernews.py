"""Hacker News collection through the public Algolia search API."""

from __future__ import annotations

import hashlib
import logging
from datetime import datetime, timezone
from typing import Any

import requests

LOGGER = logging.getLogger(__name__)
SEARCH_URL = "https://hn.algolia.com/api/v1/search_by_date"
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
    return hashlib.sha256(f"hackernews:{url}".encode("utf-8")).hexdigest()


def collect_hackernews(search_terms: list[str], since: datetime | None = None) -> list[dict[str, Any]]:
    """Search Hacker News once per configured term without post-filtering results."""
    collected_at = _utc_now()
    items: list[dict[str, Any]] = []

    for term in search_terms:
        try:
            response = requests.get(
                SEARCH_URL,
                params={"query": term, "tags": "story", "hitsPerPage": 50},
                headers={"User-Agent": USER_AGENT},
                timeout=20,
            )
            response.raise_for_status()
            for hit in response.json().get("hits", []):
                published_at = _as_utc_string(hit.get("created_at"))
                published = _parse_datetime(published_at)
                if since and (published is None or published < since):
                    continue
                hn_id = str(hit.get("objectID", ""))
                hn_url = f"https://news.ycombinator.com/item?id={hn_id}"
                url = hit.get("url") or hit.get("story_url") or hn_url
                items.append(
                    {
                        "id": _stable_id(url),
                        "source_type": "hackernews",
                        "source_name": "Hacker News",
                        "tool": None,
                        "title": hit.get("title") or hit.get("story_title") or "",
                        "url": url,
                        "published_at": published_at,
                        "collected_at": collected_at,
                        "author": hit.get("author"),
                        "text": hit.get("story_text") or "",
                        "extra": {
                            "points": hit.get("points"),
                            "num_comments": hit.get("num_comments"),
                            "hn_id": hn_id,
                            "hn_url": hn_url,
                        },
                    }
                )
        except (requests.RequestException, ValueError, TypeError, KeyError):
            LOGGER.warning("Could not search Hacker News for %s", term)
    return items
