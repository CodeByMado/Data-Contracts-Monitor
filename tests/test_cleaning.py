
from cleaning.clean_data import clean_text, remove_duplicates, clean_records


def test_clean_text():
    result = clean_text("<p>Hello &amp; World</p>")
    assert result == "Hello & World"


def test_remove_duplicates():
    records = [
        {"id": "1", "title": "Article A"},
        {"id": "2", "title": "Article B"},
        {"id": "1", "title": "Article A"}
    ]

    result = remove_duplicates(records)

    assert len(result) == 2


def test_clean_records():
    records = [
        {"id": "1", "url": "https://example.com", "title": "<b>Article</b>", "text": "<p>Hello</p>"},
        {"id": "2", "url": "https://example.com/2", "title": "", "text": "Text"}
    ]

    result = clean_records(records)

    assert len(result) == 1
    assert result[0]["title"] == "Article"
    assert result[0]["text"] == "Hello"
