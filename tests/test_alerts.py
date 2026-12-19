from pathlib import Path

from alerts.runner import run_alerts
from warehouse.db import get_connection, init_db


def test_alerts_dry_run_is_idempotent(tmp_path: Path):
    db = tmp_path / "wh.db"
    init_db(db)

    with get_connection(db) as conn:
        conn.execute(
            """
            INSERT INTO items (
                id, source_type, source_name, tool, title, url,
                published_at, collected_at, author, text, extra_json, ingested_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                "item-breaking-1",
                "github_release",
                "example/tool",
                "Gable",
                "Breaking contract update",
                "https://example.test/release",
                "2026-01-02T10:00:00Z",
                "2026-01-02T10:05:00Z",
                "dev",
                "Schema breaking change",
                "{}",
                "2026-01-02T10:05:00Z",
            ),
        )

    first_count = run_alerts(db_path=db, dry_run=True)
    second_count = run_alerts(db_path=db, dry_run=True)

    assert first_count >= 1
    assert second_count == 0
