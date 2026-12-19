from datetime import datetime, timezone

import collector.hackernews as hackernews
from collector.validation import validate_item

UTC = timezone.utc


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self.payload


def test_collect_hackernews_returns_raw_story_and_discussion_fallback(monkeypatch):
    def get(url, params, headers, timeout):
        assert url == hackernews.SEARCH_URL
        assert params["query"] == "data contract"
        assert params["hitsPerPage"] == 50
        return FakeResponse({"hits": [{"objectID": "42", "title": "Data contracts", "created_at": "2026-01-02T10:00:00Z", "author": "alice", "story_text": "Raw <b>story</b>", "points": 12, "num_comments": 3}]})

    monkeypatch.setattr(hackernews.requests, "get", get)
    items = hackernews.collect_hackernews(["data contract"], since=datetime(2026, 1, 1, tzinfo=UTC))

    assert len(items) == 1
    assert items[0]["url"] == "https://news.ycombinator.com/item?id=42"
    assert items[0]["text"] == "Raw <b>story</b>"
    assert items[0]["extra"] == {"points": 12, "num_comments": 3, "hn_id": "42", "hn_url": "https://news.ycombinator.com/item?id=42"}
    validate_item(items[0])


def test_collect_hackernews_logs_warning_and_continues(monkeypatch, caplog):
    def get(url, params, headers, timeout):
        if params["query"] == "bad":
            raise hackernews.requests.RequestException()
        return FakeResponse({"hits": []})

    monkeypatch.setattr(hackernews.requests, "get", get)

    assert hackernews.collect_hackernews(["bad", "good"]) == []
    assert caplog.messages == ["Could not search Hacker News for bad"]
