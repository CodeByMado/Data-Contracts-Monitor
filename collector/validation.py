"""Validation for the raw-item hand-off contract."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker


@lru_cache(maxsize=1)
def raw_item_validator() -> Draft202012Validator:
    """Return the validator for the stable raw collection item schema."""
    schema_path = Path(__file__).parent / "schema" / "raw_item.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    return Draft202012Validator(schema, format_checker=FormatChecker())


def validate_item(item: dict[str, Any]) -> None:
    """Raise ValidationError when an item violates the hand-off contract."""
    raw_item_validator().validate(item)
