"""Raw internet collection for the Data Contracts monitoring project."""

from __future__ import annotations

from datetime import datetime
from typing import Any


def collect_all(since: datetime | None = None) -> list[dict[str, Any]]:
    """Collect all implemented source types without importing the CLI at package load."""
    from .run import collect_all as _collect_all

    return _collect_all(since)


__all__ = ["collect_all"]
