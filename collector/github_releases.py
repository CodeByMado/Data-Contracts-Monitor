"""GitHub release and tag collection through public Atom feeds."""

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


def _as_utc_string(value: str | None) -> str | None:
    parsed = _parse_datetime(value)
    return parsed.replace(microsecond=0).isoformat().replace("+00:00", "Z") if parsed else None


def _stable_id(url: str) -> str:
    return hashlib.sha256(f"github_release:{url}".encode("utf-8")).hexdigest()


def _read_feed(url: str) -> Any:
    """Read one public Atom feed or raise when the request failed."""
    feed = feedparser.parse(url, request_headers={"User-Agent": USER_AGENT})
    if feed.get("bozo") or feed.get("status", 200) >= 400:
        raise ValueError("feed request failed")
    return feed


def _entry_published_at(entry: dict[str, Any]) -> str | None:
    """Return an entry's Atom updated timestamp as ISO 8601 UTC."""
    updated = entry.get("updated")
    if updated:
        try:
            return _as_utc_string(updated)
        except ValueError:
            pass
    updated_parsed = entry.get("updated_parsed")
    if updated_parsed:
        return datetime(*updated_parsed[:6], tzinfo=UTC).isoformat().replace("+00:00", "Z")
    return None


def _entry_text(entry: dict[str, Any]) -> str:
    """Return the feed content unchanged, when Atom supplies it."""
    content = entry.get("content", [])
    if isinstance(content, list) and content:
        return content[0].get("value", "")
    if isinstance(content, dict):
        return content.get("value", "")
    return content if isinstance(content, str) else ""


def _tag_name(entry: dict[str, Any]) -> str | None:
    """Extract the tag name from GitHub's tags Atom entry title."""
    title = entry.get("title", "")
    for prefix in ("tag: ", "tags: "):
        if title.lower().startswith(prefix):
            return title[len(prefix):]
    return title or None


def _items_from_feed(
    entries: list[dict[str, Any]],
    feed_name: str,
    repo: str,
    tool: str | None,
    since: datetime | None,
    collected_at: str,
) -> list[dict[str, Any]]:
    """Convert Atom entries to the shared raw-item format."""
    items: list[dict[str, Any]] = []
    for entry in entries:
        published_at = _entry_published_at(entry)
        published = _parse_datetime(published_at)
        if since and (published is None or published < since):
            continue
        url = entry.get("link", "")
        if not url:
            continue
        extra: dict[str, Any] = {"feed": feed_name}
        if feed_name == "tags":
            tag_name = _tag_name(entry)
            if tag_name:
                extra["tag_name"] = tag_name
        items.append(
            {
                "id": _stable_id(url),
                "source_type": "github_release",
                "source_name": repo,
                "tool": tool,
                "title": entry.get("title", ""),
                "url": url,
                "published_at": published_at,
                "collected_at": collected_at,
                "author": entry.get("author"),
                "text": _entry_text(entry),
                "extra": extra,
            }
        )
    return items


def collect_github_releases(
    repositories: list[dict[str, str]], since: datetime | None = None
) -> list[dict[str, Any]]:
    """Fetch configured GitHub release feeds, falling back to tags when empty."""
    collected_at = _utc_now()
    items: list[dict[str, Any]] = []

    for configured_repo in repositories:
        repo = configured_repo["repo"]
        try:
            releases = _read_feed(f"https://github.com/{repo}/releases.atom")
            release_entries = releases.get("entries", [])
            if release_entries:
                items.extend(
                    _items_from_feed(release_entries, "releases", repo, configured_repo.get("tool"), since, collected_at)
                )
                continue

            tags = _read_feed(f"https://github.com/{repo}/tags.atom")
            items.extend(_items_from_feed(tags.get("entries", []), "tags", repo, configured_repo.get("tool"), since, collected_at))
        except (OSError, ValueError, TypeError, KeyError):
            LOGGER.warning("Could not read GitHub feed for %s", repo)
    return items
