"""
config.py — User configuration and settings persistence for Tukdify MultiCompressor.
Stores settings in standard OS app data directories with legacy migration.
"""

from __future__ import annotations

import json
import os
import shutil
from pathlib import Path


def app_data_dir() -> Path:
    """Per-user writable directory for settings, history and logs."""
    if os.name == "nt":
        base = Path(os.environ.get("APPDATA", Path.home()))
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))

    target_dir = base / "Tukdify" / "MultiCompressor"
    target_dir.mkdir(parents=True, exist_ok=True)

    # Backward-compatible migration from legacy ~/.multicompress directory
    legacy_dir = Path.home() / ".multicompress"
    if legacy_dir.exists():
        for filename in ("settings.json", "history.json", "app.log"):
            old_file = legacy_dir / filename
            new_file = target_dir / filename
            if old_file.exists() and not new_file.exists():
                try:
                    shutil.copy2(old_file, new_file)
                except OSError:
                    pass

    return target_dir


APP_DIR = app_data_dir()
SETTINGS_FILE = APP_DIR / "settings.json"

DEFAULTS = {
    "preset": "balanced",
    "output_dir": str(Path.home() / "Downloads" / "Compressed"),
    "theme": "dark",
    "mode": "presets",  # "presets" | "target"
    "target_val": 25,
    "target_unit": "MB",
    "parallel": "Auto",
}


def load_settings() -> dict:
    """Read settings.json, filling in any missing keys with defaults."""
    try:
        data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        data = {}
    return {**DEFAULTS, **data}


def save_settings(settings: dict) -> None:
    """Write settings.json (creating the directory if needed)."""
    APP_DIR.mkdir(parents=True, exist_ok=True)
    SETTINGS_FILE.write_text(json.dumps(settings, indent=2), encoding="utf-8")
