from datetime import datetime, timezone

import collector.rss as rss
from collector.validation import validate_item

UTC = timezone.utc


def test_collect_rss_returns_valid_raw_item(monkeypatch):
    def parse(url, request_headers):
        assert url == "https://example.test/feed"
        return {
            "entries": [
                {
                    "title": "Schema update",
                    "link": "https://example.test/posts/schema-update",
                    "published": "2026-01-02T10:00:00Z",
                    "author": "Author",
                    "content": [{"value": "Raw <b>article</b> content"}],
                }
            ]
        }

    monkeypatch.setattr(rss.feedparser, "parse", parse)
    items = rss.collect_rss(
        [{"name": "Example feed", "url": "https://example.test/feed", "tool": "Example Tool"}],
        since=datetime(2026, 1, 1, tzinfo=UTC),
    )

    assert len(items) == 1
    assert items[0]["source_type"] == "rss"
    assert items[0]["text"] == "Raw <b>article</b> content"
    assert items[0]["extra"] == {"feed_url": "https://example.test/feed"}
    validate_item(items[0])


def test_collect_rss_respects_since(monkeypatch):
    monkeypatch.setattr(
        rss.feedparser,
        "parse",
        lambda url, request_headers: {"entries": [{"title": "Old", "link": "https://example.test/old", "published": "2025-12-31T23:00:00Z"}]},
    )

    assert rss.collect_rss([{"name": "Example", "url": "https://example.test/feed"}], since=datetime(2026, 1, 1, tzinfo=UTC)) == []


def test_collect_rss_logs_one_warning_and_continues(monkeypatch, caplog):
    def parse(url, request_headers):
        if url == "https://example.test/bad":
            return {"status": 404, "entries": []}
        return {"entries": [{"title": "New", "link": "https://example.test/new", "published": "2026-01-02T10:00:00Z"}]}

    monkeypatch.setattr(rss.feedparser, "parse", parse)
    items = rss.collect_rss(
        [{"name": "Bad feed", "url": "https://example.test/bad"}, {"name": "Good feed", "url": "https://example.test/good"}]
    )

    assert len(items) == 1
    assert caplog.messages == ["Could not read RSS feed for Bad feed"]
