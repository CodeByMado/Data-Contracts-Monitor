from datetime import datetime, timezone

import collector.arxiv as arxiv
from collector.validation import validate_item

UTC = timezone.utc


class FakeResponse:
    content = b"<feed />"

    def raise_for_status(self):
        return None


def test_collect_arxiv_returns_raw_abstract(monkeypatch):
    def get(url, params, headers, timeout):
        assert url == arxiv.SEARCH_URL
        assert params["search_query"] == 'all:"data contract"'
        assert params["max_results"] == 50
        return FakeResponse()

    monkeypatch.setattr(arxiv.requests, "get", get)
    monkeypatch.setattr(arxiv.feedparser, "parse", lambda content: {"entries": [{"id": "http://arxiv.org/abs/2601.00001", "title": "Data contracts", "published": "2026-01-02T10:00:00Z", "authors": [{"name": "Ada"}, {"name": "Bob"}], "summary": "Raw abstract", "tags": [{"term": "cs.DB"}], "links": [{"type": "application/pdf", "href": "http://arxiv.org/pdf/2601.00001"}]}]})

    items = arxiv.collect_arxiv(["data contract"], since=datetime(2026, 1, 1, tzinfo=UTC))

    assert len(items) == 1
    assert items[0]["author"] == "Ada, Bob"
    assert items[0]["text"] == "Raw abstract"
    assert items[0]["extra"] == {"arxiv_id": "2601.00001", "categories": ["cs.DB"], "pdf_url": "http://arxiv.org/pdf/2601.00001"}
    validate_item(items[0])


def test_collect_arxiv_waits_between_requests_and_logs_failures(monkeypatch, caplog):
    calls = []

    def get(url, params, headers, timeout):
        if params["search_query"] == 'all:"bad"':
            raise arxiv.requests.RequestException()
        return FakeResponse()

    monkeypatch.setattr(arxiv.requests, "get", get)
    monkeypatch.setattr(arxiv.feedparser, "parse", lambda content: {"entries": []})
    monkeypatch.setattr(arxiv.time, "sleep", lambda seconds: calls.append(seconds))

    assert arxiv.collect_arxiv(["bad", "good"]) == []
    assert calls == [3]
    assert caplog.messages == ["Could not search arXiv for bad"]
