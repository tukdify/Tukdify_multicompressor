"""
theme.py — Centralized semantic design tokens and styling helpers for Tukdify MultiCompressor.
Follows the Tukdify Creator Ecosystem standard (matching Tukdify Clips & Video Downloader).
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# ==============================================================================
#  SEMANTIC COLOR PALETTE (Obsidian Dark & High-Precision Accents)
# ==============================================================================
BG_OBSIDIAN = "#0A0D14"        # Root application background
SURFACE_STUDIO = "#0E131F"     # Left studio panel surface
SURFACE_CARD = "#141A29"       # Active cards, input wells, queue rows
SURFACE_ELEVATED = "#1A2236"   # Modals, dialogs, tooltip popups
SURFACE_HOVER = "#1E2638"      # Hover state for card surfaces

BORDER_SUBTLE = "#1E293B"      # Standard 1px structural borders
BORDER_HOVER = "#334155"       # Hovered control borders
BORDER_ACTIVE = "#2563EB"      # Active input / selected card ring
BORDER_CYAN = "#06B6D4"        # Dropzone & technical highlight border

TEXT_PRIMARY = "#F8FAFC"       # High-contrast headers, values, primary button text
TEXT_SECONDARY = "#94A3B8"     # Secondary labels, description text
TEXT_MUTED = "#64748B"         # Format badges, placeholders, timecodes
TEXT_DISABLED = "#475569"      # Inactive / disabled controls

BRAND_BLUE = "#2563EB"         # Primary dominant CTA ('Compress All')
BRAND_BLUE_HOVER = "#3B82F6"   # Primary CTA hover state
BRAND_BLUE_ACTIVE = "#1D4ED8"  # Primary CTA pressed state
BRAND_BLUE_BG = "#172554"      # Translucent blue pill background

BRAND_CYAN = "#06B6D4"         # Technical metrics, reduction badges, dropzone glow
BRAND_CYAN_HOVER = "#22D3EE"   # Cyan hover
BRAND_CYAN_BG = "#083344"      # Translucent cyan pill background

STATUS_SUCCESS = "#10B981"     # Completed jobs, positive % saved
STATUS_SUCCESS_BG = "#064E3B"  # Success pill background
STATUS_WARNING = "#F59E0B"     # Warnings, file locked, stopping
STATUS_WARNING_BG = "#78350F"  # Warning pill background
STATUS_ERROR = "#EF4444"       # Failure, disk full, invalid path
STATUS_ERROR_BG = "#7F1D1D"    # Error pill background
STATUS_INFO = "#3B82F6"        # Processing state

# ==============================================================================
#  GEOMETRY & RADII
# ==============================================================================
RADIUS_SM = 6                  # Badges, unit pills, small tool buttons
RADIUS_MD = 10                 # Preset pills, inputs, queue cards
RADIUS_LG = 14                 # Studio container, dropzone canvas, modals

# ==============================================================================
#  TYPOGRAPHY SCALE
# ==============================================================================
FONT_FAMILY = "Segoe UI" if sys.platform.startswith("win") else "Helvetica"
FONT_MONO = "Consolas" if sys.platform.startswith("win") else "Courier"

FONT_TITLE = (FONT_FAMILY, 15, "bold")
FONT_HEADER = (FONT_FAMILY, 13, "bold")
FONT_SUBHEADER = (FONT_FAMILY, 12, "bold")
FONT_BODY = (FONT_FAMILY, 12, "normal")
FONT_BODY_BOLD = (FONT_FAMILY, 12, "bold")
FONT_CAPTION = (FONT_FAMILY, 11, "normal")
FONT_CAPTION_BOLD = (FONT_FAMILY, 11, "bold")
FONT_BADGE = (FONT_FAMILY, 10, "bold")
FONT_MONO_BODY = (FONT_MONO, 11, "normal")
FONT_CTA = (FONT_FAMILY, 15, "bold")

# ==============================================================================
#  FORMAT BADGE SPECIFICATIONS (Clean Vector/Text Badges vs Emojis)
# ==============================================================================
FORMAT_BADGES = {
    "video": {"label": "VIDEO", "color": "#38BDF8", "bg": "#0C4A6E"},
    "image": {"label": "IMAGE", "color": "#A78BFA", "bg": "#3B0764"},
    "audio": {"label": "AUDIO", "color": "#34D399", "bg": "#064E3B"},
    "pdf":   {"label": "PDF",   "color": "#F87171", "bg": "#7F1D1D"},
    "archive":{"label":"7Z/ZIP","color": "#FBBF24", "bg": "#78350F"},
}


def format_badge_spec(kind: str) -> dict[str, str]:
    """Return styling spec for a media format badge."""
    return FORMAT_BADGES.get(kind, {"label": "FILE", "color": "#94A3B8", "bg": "#1E293B"})


def resource_dir() -> Path:
    """Directory where bundled resources live (PyInstaller _MEIPASS or source root)."""
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", os.path.dirname(sys.executable)))
    return Path(__file__).resolve().parent.parent.parent


def app_icon_path() -> Path | None:
    """Path to the canonical Tukdify Falcon Windows .ico file."""
    candidates = [
        resource_dir() / "assets" / "tukdify.ico",
        resource_dir() / "assets" / "branding" / "tukdify.ico",
        resource_dir() / "docs" / "icon.ico",
    ]
    for p in candidates:
        if p.exists():
            return p
    return None


def falcon_mark_path() -> Path | None:
    """Path to the compact 24px header Falcon mark PNG."""
    candidates = [
        resource_dir() / "assets" / "branding" / "tukdify_mark_24.png",
        resource_dir() / "assets" / "branding" / "tukdify_falcon_256.png",
        resource_dir() / "assets" / "tukdify.ico",
    ]
    for p in candidates:
        if p.exists():
            return p
    return None
