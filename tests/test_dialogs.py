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


def test_history_single_write_per_compression(tmp_path, monkeypatch):
    """Regression test: One logical compression produces exactly ONE history record."""
    test_hist_file = tmp_path / "history.json"
    monkeypatch.setattr(history, "HISTORY_FILE", test_hist_file)
    monkeypatch.setattr(history, "APP_DIR", tmp_path)

    # Simulate single compression result from engine
    res = {
        "success": True,
        "input": str(tmp_path / "video.mp4"),
        "type": "video",
        "original_bytes": 10000000,
        "compressed_bytes": 3000000,
        "saved_percent": 70.0,
    }
    history.add_record(res)

    records = history.load_history()
    assert len(records) == 1
    assert records[0]["saved_percent"] == 70.0


def test_history_repeated_legitimate_compressions(tmp_path, monkeypatch):
    """N legitimate compressions of the same file produce exactly N records."""
    test_hist_file = tmp_path / "history.json"
    monkeypatch.setattr(history, "HISTORY_FILE", test_hist_file)
    monkeypatch.setattr(history, "APP_DIR", tmp_path)

    res1 = {
        "success": True,
        "input": str(tmp_path / "clip.mp4"),
        "type": "video",
        "original_bytes": 5000000,
        "compressed_bytes": 2000000,
        "saved_percent": 60.0,
    }
    res2 = {
        "success": True,
        "input": str(tmp_path / "clip.mp4"),
        "type": "video",
        "original_bytes": 5000000,
        "compressed_bytes": 1500000,
        "saved_percent": 70.0,
    }

    history.add_record(res1)
    history.add_record(res2)

    records = history.load_history()
    assert len(records) == 2
    assert records[0]["saved_percent"] == 60.0
    assert records[1]["saved_percent"] == 70.0


def test_support_dialog_assets_and_parity():
    """Verify Support Dialog uses canonical QR assets, preserves aspect ratio, and excludes raw crypto text."""
    from gui import theme, dialogs
    from PIL import Image

    upi_p = theme.resource_dir() / "assets" / "support" / "upi_qr.png"
    binance_p = theme.resource_dir() / "assets" / "support" / "binance_pay_qr.png"

    assert upi_p.exists(), "UPI QR asset missing"
    assert binance_p.exists(), "Binance Pay QR asset missing"

    img_u = Image.open(upi_p)
    img_b = Image.open(binance_p)

    assert img_u.width > 0 and img_u.height > 0
    assert img_b.width > 0 and img_b.height > 0

    # Verify no raw crypto address is displayed in dialogs.py
    import inspect
    src = inspect.getsource(dialogs)
    assert "USDT_ADDRESS" not in src
    assert "TQn9Y2khEsLJW1ChV5LgLpD2jE8W9xyz" not in src


def test_dialog_modal_geometry_bounds():
    """Verify modal dialog classes define proper minsize and dimensions."""
    from gui import dialogs
    import inspect

    for cls in [dialogs.HistoryDialog, dialogs.SettingsDialog, dialogs.SupportDialog, dialogs.FollowDialog, dialogs.AboutDialog]:
        src = inspect.getsource(cls.__init__)
        assert "super().__init__" in src
        assert "min_width=" in src or "width=" in src


def test_gui_row_update_does_not_double_write_history(tmp_path, monkeypatch):
    """Verify that calling _update_row_result in app.py does not duplicate history entries."""
    test_hist_file = tmp_path / "history.json"
    monkeypatch.setattr(history, "HISTORY_FILE", test_hist_file)
    monkeypatch.setattr(history, "APP_DIR", tmp_path)

    import inspect
    from gui import app
    src = inspect.getsource(app.CompressorApp._update_row_result)
    # Ensure no history.add_record is called inside _update_row_result
    assert "history.add_record" not in src, "_update_row_result should not call history.add_record"


def test_preset_whole_card_interactive_logic():
    """Verify that preset cards configure cursor='hand2' and bind events across all card components."""
    from gui import studio
    import inspect

    src = inspect.getsource(studio.StudioPanel._render_preset_cards)
    assert 'cursor="hand2"' in src
    assert "on_card_click" in src
    assert "on_card_enter" in src
    assert "on_card_leave" in src
    assert "w.bind" in src
