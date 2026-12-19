from datetime import datetime, timezone

import collector.github_releases as github_releases
from collector.validation import validate_item

UTC = timezone.utc


def atom_entry(title, url, updated="2026-01-02T10:00:00Z", content="", author="maintainer"):
    return {
        "title": title,
        "link": url,
        "updated": updated,
        "content": [{"value": content}],
        "author": author,
    }


def test_collect_github_releases_reads_release_atom_feed(monkeypatch):
    def parse(url, request_headers):
        assert url == "https://github.com/example/tool/releases.atom"
        return {"entries": [atom_entry("Version 1", "https://github.com/example/tool/releases/tag/v1.0.0", content="Raw <b>notes</b>")]}

    monkeypatch.setattr(github_releases.feedparser, "parse", parse)
    items = github_releases.collect_github_releases(
        [{"repo": "example/tool", "tool": "Example Tool"}], since=datetime(2026, 1, 1, tzinfo=UTC)
    )

    assert len(items) == 1
    assert items[0]["text"] == "Raw <b>notes</b>"
    assert items[0]["extra"] == {"feed": "releases"}
    validate_item(items[0])


def test_collect_github_releases_falls_back_to_tags_atom_feed(monkeypatch):
    def parse(url, request_headers):
        if url.endswith("releases.atom"):
            return {"entries": []}
        assert url == "https://github.com/example/tool/tags.atom"
        return {"entries": [atom_entry("tag: v2.0.0", "https://github.com/example/tool/tree/v2.0.0")]}

    monkeypatch.setattr(github_releases.feedparser, "parse", parse)
    items = github_releases.collect_github_releases([{"repo": "example/tool"}], since=datetime(2026, 1, 1, tzinfo=UTC))

    assert len(items) == 1
    assert items[0]["extra"] == {"feed": "tags", "tag_name": "v2.0.0"}
    validate_item(items[0])


def test_collect_github_releases_returns_nothing_for_empty_repo(monkeypatch):
    monkeypatch.setattr(github_releases.feedparser, "parse", lambda url, request_headers: {"entries": []})

    assert github_releases.collect_github_releases([{"repo": "example/empty"}]) == []


def test_collect_github_releases_logs_one_warning_for_failed_feed(monkeypatch, caplog):
    monkeypatch.setattr(github_releases.feedparser, "parse", lambda url, request_headers: {"status": 404, "entries": []})

    assert github_releases.collect_github_releases([{"repo": "example/missing"}]) == []
    assert caplog.messages == ["Could not read GitHub feed for example/missing"]
