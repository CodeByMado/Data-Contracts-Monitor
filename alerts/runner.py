from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from alerts.notifier import send_email_alert
from alerts.rules import find_matching_alerts
from warehouse.db import DEFAULT_DB_PATH, get_connection, init_db


def run_alerts(db_path: Path | str = DEFAULT_DB_PATH, dry_run: bool = True) -> int:
    init_db(db_path)
    now = datetime.now(timezone.utc).isoformat()

    with get_connection(db_path) as conn:
        matches = find_matching_alerts(conn)
        if not matches:
            print("Aucune nouvelle alerte.")
            return 0

        status, detail = send_email_alert(matches, dry_run=dry_run)
        channel = "dry_run" if dry_run else "email"
        print(detail)
        print(f"status={status} count={len(matches)} detail={detail}")

        for m in matches:
            conn.execute(
                """
                INSERT OR IGNORE INTO alerts_log (
                    rule_id, item_id, fingerprint, triggered_at, channel, status
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (m.rule_id, m.item_id, m.fingerprint, now, channel, status),
            )
    return len(matches)


def main() -> None:
    parser = argparse.ArgumentParser(description="Évalue les règles d'alerte et envoie les notifications.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB_PATH)
    parser.add_argument("--send", action="store_true", help="Envoie réellement l'email via SMTP.")
    args = parser.parse_args()
    run_alerts(db_path=args.db, dry_run=not args.send)


if __name__ == "__main__":
    main()

