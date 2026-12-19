from collector.validation import validate_item


def test_raw_item_schema_rejects_extra_fields():
    item = {
        "id": "abc",
        "source_type": "github_release",
        "source_name": "example/tool",
        "tool": None,
        "title": "Release",
        "url": "https://example.test/release",
        "published_at": None,
        "collected_at": "2026-01-01T00:00:00Z",
        "author": None,
        "text": "raw",
        "extra": {},
    }
    validate_item(item)
