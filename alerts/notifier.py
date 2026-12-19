from __future__ import annotations

import os
import smtplib
from email.message import EmailMessage
from typing import Iterable

from alerts.rules import AlertMatch


def format_digest(matches: Iterable[AlertMatch]) -> str:
    lines = ["Veille Data Contracts — Nouvelles alertes :", ""]
    for m in matches:
        tool_info = f" [{m.tool}]" if m.tool else ""
        lines.append(f"- ({m.rule_name}){tool_info} {m.title} — {m.url}")
    return "\n".join(lines)


def send_email_alert(matches: list[AlertMatch], dry_run: bool = True) -> tuple[str, str]:
    body = format_digest(matches)
    if dry_run:
        return "dry_run", body

    host = os.getenv("SMTP_HOST")
    alert_to = os.getenv("ALERT_TO")
    if not host or not alert_to:
        return "skipped", "SMTP_HOST ou ALERT_TO manquant"

    port = int(os.getenv("SMTP_PORT", "587"))
    user = os.getenv("SMTP_USER")
    password = os.getenv("SMTP_PASSWORD")
    sender = os.getenv("SMTP_FROM", user or "alerts@datacontracts.local")

    msg = EmailMessage()
    msg["Subject"] = f"[Data Contracts] {len(matches)} nouvelle(s) alerte(s)"
    msg["From"] = sender
    msg["To"] = alert_to
    msg.set_content(body)

    try:
        with smtplib.SMTP(host, port, timeout=15) as server:
            server.starttls()
            if user and password:
                server.login(user, password)
            server.send_message(msg)
        return "sent", "OK"
    except Exception as exc:
        return "failed", str(exc)
