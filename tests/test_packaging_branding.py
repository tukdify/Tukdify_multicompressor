"""
test_packaging_branding.py — Automated validation for Windows packaging, metadata, and branding.
"""

from __future__ import annotations
import hashlib
from pathlib import Path
import pytest

from compressor import __version__, __app_name__
from gui.theme import app_icon_path, resource_dir

CLIPS_ICO_SHA256 = "b056e91e5cbd2835c1f08888f2e12169c3aeee02dccbefa62f2c02a082f11ef3"


def test_canonical_ico_checksum():
    """Verify assets/tukdify.ico matches the canonical Tukdify Falcon ICO hash."""
    root = resource_dir()
    ico_path = root / "assets" / "tukdify.ico"
    assert ico_path.exists(), "assets/tukdify.ico must exist"

    with open(ico_path, "rb") as f:
        h = hashlib.sha256(f.read()).hexdigest()
    assert h == CLIPS_ICO_SHA256, f"assets/tukdify.ico SHA256 mismatch! Got {h}, expected {CLIPS_ICO_SHA256}"


def test_no_legacy_branding_in_assets():
    """Ensure no obsolete generic icons or legacy branding exist in assets."""
    root = resource_dir()
    assert not (root / "assets" / "logo.png").exists(), "Old assets/logo.png must not exist"
    assert not (root / "assets" / "icon.ico").exists(), "Old assets/icon.ico must not exist"


def test_windows_version_metadata():
    """Verify version_info.txt contains correct metadata for v1.0.0."""
    root = resource_dir()
    vinfo_path = root / "version_info.txt"
    assert vinfo_path.exists(), "version_info.txt must exist"

    content = vinfo_path.read_text(encoding="utf-8")
    assert "filevers=(1, 0, 0, 0)" in content
    assert "prodvers=(1, 0, 0, 0)" in content
    assert "'CompanyName', 'Tukdify'" in content
    assert "'FileDescription', 'Tukdify MultiCompressor'" in content
    assert "'FileVersion', '1.0.0.0'" in content
    assert "'OriginalFilename', 'Tukdify-MultiCompressor.exe'" in content
    assert "'ProductName', 'Tukdify MultiCompressor'" in content
    assert "'ProductVersion', '1.0.0.0'" in content


def test_inno_setup_installer_script():
    """Verify installer/tukdify.iss configuration, context menu, and shortcuts."""
    root = resource_dir()
    iss_path = root / "installer" / "tukdify.iss"
    assert iss_path.exists(), "installer/tukdify.iss must exist"

    content = iss_path.read_text(encoding="utf-8")
    assert '#define MyAppName "Tukdify MultiCompressor"' in content
    assert '#define MyAppVersion "1.0.0"' in content
    assert '#define MyAppExeName "Tukdify-MultiCompressor.exe"' in content
    assert '#define MyAppPublisher "Tukdify"' in content
    assert "SetupIconFile=..\\assets\\tukdify.ico" in content
    assert "OutputBaseFilename=Tukdify-MultiCompressor-Setup-{#MyAppVersion}" in content
    assert 'Name: "{autoprograms}\\{#MyAppName}"; Filename: "{app}\\{#MyAppExeName}"' in content
    assert 'Name: "{autodesktop}\\{#MyAppName}"; Filename: "{app}\\{#MyAppExeName}"; Tasks: desktopicon' in content
    assert "Compress with Tukdify MultiCompressor" in content
    assert "UninstallDisplayIcon={app}\\{#MyAppExeName}" in content
    assert "UninstallDisplayName={#MyAppName}" in content


def test_pyinstaller_spec_file():
    """Verify tukdify.spec packaging configuration."""
    root = resource_dir()
    spec_path = root / "tukdify.spec"
    assert spec_path.exists(), "tukdify.spec must exist"

    content = spec_path.read_text(encoding="utf-8")
    assert 'name="Tukdify-MultiCompressor"' in content
    assert 'icon="assets/tukdify.ico"' in content
    assert 'version="version_info.txt"' in content
    assert "upx=False" in content


def test_app_user_model_id_is_canonical():
    """Verify AppUserModelID in src/gui/app.py is stable Tukdify.MultiCompressor."""
    root = resource_dir()
    app_py = root / "src" / "gui" / "app.py"
    assert app_py.exists()

    content = app_py.read_text(encoding="utf-8")
    assert 'SetCurrentProcessExplicitAppUserModelID("Tukdify.MultiCompressor")' in content


def test_app_version_is_1_0_0():
    """Verify package version is 1.0.0."""
    assert __version__ == "1.0.0"
    assert __app_name__ == "Tukdify MultiCompressor"
