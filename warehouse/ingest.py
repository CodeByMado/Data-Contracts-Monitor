from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from warehouse.db import DEFAULT_DB_PATH, get_connection, init_db

DEFAULT_INPUT_PATH = Path("data/cleaned/cleaned_items.jsonl")


@dataclass
class IngestStats:
    read: int = 0
    inserted: int = 0
    skipped_duplicates: int = 0
    invalid: int = 0


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def ingest_jsonl(
    input_path: Path | str = DEFAULT_INPUT_PATH,
    db_path: Path | str = DEFAULT_DB_PATH,
) -> IngestStats:
    init_db(db_path)
    src = Path(input_path)
    stats = IngestStats()

    if not src.exists():
        raise FileNotFoundError(f"Fichier introuvable : {src}")

    ingested_at = _utc_now_iso()

    with get_connection(db_path) as conn:
        for line in src.read_text(encoding="utf-8").splitlines():
            raw = line.strip()
            if not raw:
                continue
            stats.read += 1

            try:
                record: dict[str, Any] = json.loads(raw)
            except json.JSONDecodeError:
                stats.invalid += 1
                continue

            item_id = record.get("id")
            if not item_id:
                stats.invalid += 1
                continue

            extra = record.get("extra")
            if isinstance(extra, str):
                extra_json = extra
            else:
                extra_json = json.dumps(extra if extra is not None else {}, ensure_ascii=False)

            cur = conn.execute(
                """
                INSERT OR IGNORE INTO items (
                    id, source_type, source_name, tool, title, url,
                    published_at, collected_at, author, text, extra_json, ingested_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    str(item_id),
                    str(record.get("source_type") or "unknown"),
                    str(record.get("source_name") or "unknown"),
                    record.get("tool"),
                    str(record.get("title") or ""),
                    str(record.get("url") or ""),
                    record.get("published_at"),
                    str(record.get("collected_at") or ingested_at),
                    record.get("author"),
                    str(record.get("text") or ""),
                    extra_json,
                    ingested_at,
                ),
            )
            if cur.rowcount == 1:
                stats.inserted += 1
            else:
                stats.skipped_duplicates += 1

    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingère cleaned_items.jsonl dans l'entrepôt SQLite.")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT_PATH)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB_PATH)
    args = parser.parse_args()

    stats = ingest_jsonl(args.input, args.db)
    print(
        f"read={stats.read} inserted={stats.inserted} "
        f"skipped_duplicates={stats.skipped_duplicates} invalid={stats.invalid}"
    )


if __name__ == "__main__":
    main()
