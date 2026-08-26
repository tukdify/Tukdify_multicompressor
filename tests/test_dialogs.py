"""
test_dialogs.py — Unit tests for Phase 4 ecosystem modals and dialogs.
Verifies History, Settings, Support, Follow, and About logic without opening real windows.
"""

import json
from pathlib import Path
from compressor import config, history, __version__, __app_name__


def test_history_logging_and_stats(tmp_path, monkeypatch):
    """Test history add, load, clear and stats aggregation."""
    test_hist_file = tmp_path / "history.json"
    monkeypatch.setattr(history, "HISTORY_FILE", test_hist_file)
    monkeypatch.setattr(history, "APP_DIR", tmp_path)

    assert history.load_history() == []
    stats = history.lifetime_stats()
    assert stats["files"] == 0
    assert stats["saved_bytes"] == 0

    # Add records
    rec1 = {
        "input": "/path/to/test1.mp4",
        "type": "video",
        "original_bytes": 1000000,
        "compressed_bytes": 400000,
        "saved_percent": 60.0,
        "success": True,
    }
    rec2 = {
        "input": "/path/to/test2.png",
        "type": "image",
        "original_bytes": 500000,
        "compressed_bytes": 100000,
        "saved_percent": 80.0,
        "success": True,
    }
    rec3 = {
        "input": "/path/to/corrupt.mp4",
        "type": "video",
        "original_bytes": 1000,
        "compressed_bytes": 1000,
        "saved_percent": 0.0,
        "success": False,
    }

    history.add_record(rec1)
    history.add_record(rec2)
    history.add_record(rec3)

    records = history.load_history()
    assert len(records) == 3

    st = history.lifetime_stats()
    assert st["files"] == 2
    assert st["total_records"] == 3
    assert st["saved_bytes"] == 1000000
    assert st["avg_percent"] == 70.0

    # Test clear history
    history.clear_history()
    assert history.load_history() == []
    assert history.lifetime_stats()["files"] == 0


def test_settings_persistence(tmp_path, monkeypatch):
    """Test loading and saving settings via config."""
    monkeypatch.setattr(config, "APP_DIR", tmp_path)
    monkeypatch.setattr(config, "SETTINGS_FILE", tmp_path / "settings.json")

    s = config.load_settings()
    assert "preset" in s

    s["preset"] = "high_quality"
    s["parallel"] = "2"
    s["target_unit"] = "KB"
    config.save_settings(s)

    reloaded = config.load_settings()
    assert reloaded["preset"] == "high_quality"
    assert reloaded["parallel"] == "2"
    assert reloaded["target_unit"] == "KB"


def test_ecosystem_links_validity():
    """Verify ecosystem links in dialogs are canonical HTTPS URLs."""
    from gui import dialogs
    import inspect
    src = inspect.getsource(dialogs)
    assert "https://github.com/Tukdify" in src
    assert "https://github.com/Tukdify/Tukdify-clips" in src
    assert "https://github.com/Tukdify/Tukdify-Multicompressor" in src
    assert "https://github.com/sourabh-jangid-dev/" in src
    assert "BHARATPE09U9D1V8U2Z32983@yesbankltd" in src
    assert "Mr. Sourabh Jangid" in src


def test_app_version_consistency():
    """Verify version consistency across modules."""
    import compressor
    from gui import header
    assert compressor.__version__ == "1.0.0"
    assert compressor.__app_name__ == "Tukdify MultiCompressor"
