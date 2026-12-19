import sqlite3
from pathlib import Path

DEFAULT_DB_PATH = Path("data/warehouse.db")

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS items (
    id TEXT PRIMARY KEY,
    source_type TEXT NOT NULL,
    source_name TEXT NOT NULL,
    tool TEXT,
    title TEXT NOT NULL,
    url TEXT NOT NULL,
    published_at TEXT,
    collected_at TEXT NOT NULL,
    author TEXT,
    text TEXT NOT NULL,
    extra_json TEXT NOT NULL DEFAULT '{}',
    ingested_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_items_source_type ON items(source_type);
CREATE INDEX IF NOT EXISTS idx_items_tool ON items(tool);
CREATE INDEX IF NOT EXISTS idx_items_published_at ON items(published_at);

CREATE TABLE IF NOT EXISTS alert_rules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    rule_type TEXT NOT NULL,       -- 'keyword', 'tool', 'source_type'
    pattern TEXT NOT NULL,         -- ex: 'breaking', 'open-data-contract-standard'
    cooldown_hours INTEGER NOT NULL DEFAULT 24,
    active INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS alerts_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    rule_id INTEGER NOT NULL,
    item_id TEXT,
    fingerprint TEXT NOT NULL UNIQUE,
    triggered_at TEXT NOT NULL,
    channel TEXT NOT NULL,         -- 'email' ou 'dry_run'
    status TEXT NOT NULL,          -- 'sent', 'failed', 'skipped'
    FOREIGN KEY (rule_id) REFERENCES alert_rules(id),
    FOREIGN KEY (item_id) REFERENCES items(id)
);
"""


def get_connection(db_path: Path | str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: Path | str = DEFAULT_DB_PATH) -> None:
    with get_connection(db_path) as conn:
        conn.executescript(SCHEMA_SQL)
