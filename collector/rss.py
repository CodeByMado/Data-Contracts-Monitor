"""RSS and Atom feed connector."""

from __future__ import annotations

import hashlib
import logging
from datetime import datetime, timezone
from typing import Any

import feedparser

LOGGER = logging.getLogger(__name__)
USER_AGENT = "data-contracts-monitor-collector/0.1"
UTC = timezone.utc


def _utc_now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(UTC)


def _entry_published_at(entry: dict[str, Any]) -> str | None:
    """Return an entry's published, or updated, timestamp as ISO 8601 UTC."""
    for field in ("published", "updated"):
        value = entry.get(field)
        if value:
            try:
                parsed = _parse_datetime(value)
                return parsed.replace(microsecond=0).isoformat().replace("+00:00", "Z") if parsed else None
            except ValueError:
                continue
    for field in ("published_parsed", "updated_parsed"):
        parsed = entry.get(field)
        if parsed:
            return datetime(*parsed[:6], tzinfo=UTC).isoformat().replace("+00:00", "Z")
    return None


def _entry_text(entry: dict[str, Any]) -> str:
    """Return feed content unchanged, when the feed supplies it."""
    content = entry.get("content", [])
    if isinstance(content, list) and content:
        return content[0].get("value", "")
    if isinstance(content, dict):
        return content.get("value", "")
    if isinstance(content, str):
        return content
    return entry.get("summary", "")


def _stable_id(url: str) -> str:
    return hashlib.sha256(f"rss:{url}".encode("utf-8")).hexdigest()


def collect_rss(feeds: list[dict[str, str]], since: datetime | None = None) -> list[dict[str, Any]]:
    """Fetch configured RSS or Atom feeds without changing their entry text."""
    collected_at = _utc_now()
    items: list[dict[str, Any]] = []

    for configured_feed in feeds:
        feed_url = configured_feed["url"]
        try:
            feed = feedparser.parse(feed_url, request_headers={"User-Agent": USER_AGENT})
            if feed.get("bozo") or feed.get("status", 200) >= 400:
                raise ValueError("feed request failed")
            for entry in feed.get("entries", []):
                published_at = _entry_published_at(entry)
                published = _parse_datetime(published_at)
                if since and (published is None or published < since):
                    continue
                url = entry.get("link", "")
                if not url:
                    continue
                items.append(
                    {
                        "id": _stable_id(url),
                        "source_type": "rss",
                        "source_name": configured_feed["name"],
                        "tool": configured_feed.get("tool"),
                        "title": entry.get("title", ""),
                        "url": url,
                        "published_at": published_at,
                        "collected_at": collected_at,
                        "author": entry.get("author"),
                        "text": _entry_text(entry),
                        "extra": {"feed_url": feed_url},
                    }
                )
        except (OSError, ValueError, TypeError, KeyError):
            LOGGER.warning("Could not read RSS feed for %s", configured_feed.get("name", feed_url))
    return items
