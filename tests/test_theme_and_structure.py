from pathlib import Path
from compressor import __version__, __app_name__, config, presets
from gui import theme


def test_app_identity():
    assert __app_name__ == "Tukdify MultiCompressor"
    assert __version__ == "1.0.0"


def test_theme_tokens():
    assert theme.BG_OBSIDIAN == "#0A0D14"
    assert theme.SURFACE_STUDIO == "#0E131F"
    assert theme.SURFACE_CARD == "#141A29"
    assert theme.BRAND_BLUE == "#2563EB"
    assert theme.BRAND_CYAN == "#06B6D4"


def test_format_badges():
    for kind in ("video", "image", "audio", "pdf", "archive"):
        spec = theme.format_badge_spec(kind)
        assert "label" in spec
        assert "color" in spec
        assert "bg" in spec
        assert spec["color"].startswith("#")


def test_asset_resolvers():
    ico = theme.app_icon_path()
    assert ico is not None
    assert ico.exists()

    mark = theme.falcon_mark_path()
    assert mark is not None
    assert mark.exists()


def test_preset_resolver():
    p = presets.get_preset("balanced")
    assert p.video_crf == 24
    assert p.image_quality == 80

    custom = presets.make_custom_preset(
        image_quality=92,
        image_max_dim=2160,
        video_crf=19,
        video_max_height=1440,
        audio_bitrate=192,
    )
    assert custom.video_crf == 19
    assert custom.image_quality == 92


def test_config_paths():
    app_dir = config.app_data_dir()
    assert app_dir.exists()
    assert "Tukdify" in str(app_dir)
