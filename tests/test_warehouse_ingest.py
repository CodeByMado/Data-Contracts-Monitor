import json
from warehouse.ingest import ingest_jsonl


def test_ingest_is_idempotent(tmp_path):
    jsonl = tmp_path / "cleaned_items.jsonl"
    row = {
        "id": "item-1",
        "source_type": "rss",
        "source_name": "Feed",
        "tool": None,
        "title": "Title",
        "url": "https://example.test",
        "published_at": None,
        "collected_at": "2026-01-01T00:00:00Z",
        "author": None,
        "text": "Body",
        "extra": {"k": "v"},
    }
    jsonl.write_text(json.dumps(row) + "\n" + json.dumps(row) + "\n", encoding="utf-8")

    db = tmp_path / "wh.db"
    s1 = ingest_jsonl(jsonl, db)
    assert s1.read == 2
    assert s1.inserted == 1
    assert s1.skipped_duplicates == 1

    s2 = ingest_jsonl(jsonl, db)
    assert s2.inserted == 0
    assert s2.skipped_duplicates == 2
