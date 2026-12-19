from __future__ import annotations

import hashlib
import sqlite3
from dataclasses import dataclass


@dataclass
class AlertMatch:
    rule_id: int
    rule_name: str
    item_id: str
    title: str
    url: str
    tool: str | None
    source_type: str
    fingerprint: str


def build_fingerprint(rule_id: int, item_id: str) -> str:
    raw = f"{rule_id}:{item_id}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def ensure_default_rules(conn: sqlite3.Connection) -> None:
    defaults = [
        ("releases_github", "source_type", "github_release", 24, 1),
        ("keyword_contract", "keyword", "contract", 24, 1),
        ("keyword_breaking", "keyword", "breaking", 12, 1),
    ]
    for name, rule_type, pattern, cooldown_hours, active in defaults:
        conn.execute(
            """
            INSERT OR IGNORE INTO alert_rules (name, rule_type, pattern, cooldown_hours, active)
            VALUES (?, ?, ?, ?, ?)
            """,
            (name, rule_type, pattern, cooldown_hours, active),
        )


def match_item_against_rule(row: sqlite3.Row, rule_type: str, pattern: str) -> bool:
    pat = pattern.strip().lower()
    if not pat:
        return False
    if rule_type == "source_type":
        return (row["source_type"] or "").lower() == pat
    if rule_type == "tool":
        return (row["tool"] or "").lower() == pat
    if rule_type == "keyword":
        haystack = f"{row['title'] or ''} {row['text'] or ''}".lower()
        return pat in haystack
    return False


def find_matching_alerts(conn: sqlite3.Connection, limit: int = 200) -> list[AlertMatch]:
    ensure_default_rules(conn)
    rules = conn.execute(
        "SELECT id, name, rule_type, pattern, cooldown_hours FROM alert_rules WHERE active = 1"
    ).fetchall()
    items = conn.execute(
        """
        SELECT id, source_type, tool, title, url, text
        FROM items
        ORDER BY ingested_at DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()

    matches: list[AlertMatch] = []
    for rule in rules:
        for item in items:
            if match_item_against_rule(item, rule["rule_type"], rule["pattern"]):
                fp = build_fingerprint(rule["id"], item["id"])
                already = conn.execute(
                    "SELECT 1 FROM alerts_log WHERE fingerprint = ?",
                    (fp,),
                ).fetchone()
                if already:
                    continue
                matches.append(
                    AlertMatch(
                        rule_id=rule["id"],
                        rule_name=rule["name"],
                        item_id=item["id"],
                        title=item["title"],
                        url=item["url"],
                        tool=item["tool"],
                        source_type=item["source_type"],
                        fingerprint=fp,
                    )
                )
    return matches
