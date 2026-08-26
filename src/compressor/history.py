"""
history.py — Persistent compression run metrics and lifetime statistics logger.
Stores records in standard app data directory with aggregation helpers.
"""

from __future__ import annotations

import json
from datetime import datetime

from .config import APP_DIR

HISTORY_FILE = APP_DIR / "history.json"


def add_record(result: dict) -> None:
    """Append one compression result to the history log."""
    records = load_history()
    records.append({
        "time": datetime.now().isoformat(timespec="seconds"),
        "name": result.get("input", ""),
        "type": result.get("type", ""),
        "original_bytes": result.get("original_bytes", 0),
        "compressed_bytes": result.get("compressed_bytes", 0),
        "saved_percent": result.get("saved_percent", 0),
        "success": result.get("success", False),
    })
    APP_DIR.mkdir(parents=True, exist_ok=True)
    HISTORY_FILE.write_text(json.dumps(records, indent=2), encoding="utf-8")


def load_history() -> list[dict]:
    """Return the full history list (empty if none yet)."""
    try:
        return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def clear_history() -> None:
    """Clear all records from the history log."""
    APP_DIR.mkdir(parents=True, exist_ok=True)
    HISTORY_FILE.write_text(json.dumps([], indent=2), encoding="utf-8")


def lifetime_stats() -> dict:
    """Aggregate totals across all history for dashboard display."""
    records = load_history()
    successful = [r for r in records if r.get("success", False)]
    before = sum(r["original_bytes"] for r in successful)
    after = sum(r["compressed_bytes"] for r in successful)
    saved = max(0, before - after)
    avg_pct = (sum(r.get("saved_percent", 0) for r in successful) / len(successful)) if successful else 0.0

    return {
        "files": len(successful),
        "total_records": len(records),
        "saved_bytes": saved,
        "total_before": before,
        "total_after": after,
        "avg_percent": avg_pct,
    }
