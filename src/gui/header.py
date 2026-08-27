"""
header.py — Top global navigation header for Tukdify MultiCompressor.
Houses brand identity, Falcon mark, version badge, and navigation action pills.
"""

from __future__ import annotations

from collections.abc import Callable

import customtkinter as ctk
from PIL import Image

from compressor import __app_name__, __version__

from . import theme


class HeaderBar(ctk.CTkFrame):
    """56px high-contrast top navigation bar with brand mark and action pills."""

    def __init__(
        self,
        parent,
        on_history_click: Callable[[], None] | None = None,
        on_settings_click: Callable[[], None] | None = None,
        on_follow_click: Callable[[], None] | None = None,
        on_support_click: Callable[[], None] | None = None,
        on_about_click: Callable[[], None] | None = None,
        **kwargs,
    ):
        super().__init__(
            parent,
            fg_color=theme.SURFACE_STUDIO,
            corner_radius=0,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            height=56,
            **kwargs,
        )
        self.pack_propagate(False)

        self._on_history_click = on_history_click
        self._on_settings_click = on_settings_click
        self._on_follow_click = on_follow_click
        self._on_support_click = on_support_click
        self._on_about_click = on_about_click

        self._falcon_photo: ctk.CTkImage | None = None
        self._build_header()

    def _build_header(self) -> None:
        # ---- Left: Falcon Mark + App Title + Version Badge + Offline Pill ----
        brand_frame = ctk.CTkFrame(self, fg_color="transparent")
        brand_frame.pack(side="left", padx=16, pady=8)

        # Falcon Mark (24px)
        falcon_p = theme.falcon_mark_path()
        if falcon_p and falcon_p.exists():
            try:
                pil_img = Image.open(falcon_p)
                self._falcon_photo = ctk.CTkImage(
                    light_image=pil_img, dark_image=pil_img, size=(24, 24)
                )
                icon_lbl = ctk.CTkLabel(brand_frame, image=self._falcon_photo, text="")
                icon_lbl.pack(side="left", padx=(0, 10))
            except Exception:
                pass

        # Title
        title_lbl = ctk.CTkLabel(
            brand_frame,
            text=__app_name__,
            font=theme.FONT_TITLE,
            text_color=theme.TEXT_PRIMARY,
        )
        title_lbl.pack(side="left", padx=(0, 8))

        # Version Badge
        v_badge = ctk.CTkFrame(
            brand_frame,
            fg_color=theme.SURFACE_CARD,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            corner_radius=theme.RADIUS_SM,
        )
        v_badge.pack(side="left", padx=(0, 4))
        ctk.CTkLabel(
            v_badge,
            text=f"v{__version__}",
            font=theme.FONT_BADGE,
            text_color=theme.TEXT_MUTED,
            padx=6,
            pady=1,
        ).pack()

        # Offline Privacy Indicator
        privacy_badge = ctk.CTkFrame(
            brand_frame,
            fg_color=theme.STATUS_SUCCESS_BG,
            border_width=1,
            border_color=theme.STATUS_SUCCESS,
            corner_radius=theme.RADIUS_SM,
        )
        privacy_badge.pack(side="left", padx=6)
        ctk.CTkLabel(
            privacy_badge,
            text="OFFLINE",
            font=theme.FONT_BADGE,
            text_color=theme.STATUS_SUCCESS,
            padx=6,
            pady=1,
        ).pack()

        # ---- Right: Navigation Action Pills ----
        nav_frame = ctk.CTkFrame(self, fg_color="transparent")
        nav_frame.pack(side="right", padx=16, pady=10)

        def make_pill(text: str, cmd, is_accent: bool = False, width: int = 68):
            btn = ctk.CTkButton(
                nav_frame,
                text=text,
                width=width,
                height=30,
                fg_color=theme.BRAND_BLUE_BG if is_accent else theme.SURFACE_CARD,
                hover_color=theme.BRAND_BLUE if is_accent else theme.SURFACE_HOVER,
                border_width=1,
                border_color=theme.BORDER_ACTIVE if is_accent else theme.BORDER_SUBTLE,
                font=theme.FONT_CAPTION_BOLD,
                text_color=theme.TEXT_PRIMARY if is_accent else theme.TEXT_SECONDARY,
                corner_radius=theme.RADIUS_SM,
                cursor="hand2",
                command=cmd,
            )
            btn.pack(side="left", padx=3)
            return btn

        self.btn_history = make_pill("History", self._handle_history, width=70)
        self.btn_settings = make_pill("Settings", self._handle_settings, width=72)
        self.btn_follow = make_pill("Follow", self._handle_follow, width=64)
        self.btn_support = make_pill("Support", self._handle_support, is_accent=True, width=74)
        self.btn_about = make_pill("About", self._handle_about, width=60)

    def _handle_history(self) -> None:
        if self._on_history_click:
            self._on_history_click()

    def _handle_settings(self) -> None:
        if self._on_settings_click:
            self._on_settings_click()

    def _handle_follow(self) -> None:
        if self._on_follow_click:
            self._on_follow_click()

    def _handle_support(self) -> None:
        if self._on_support_click:
            self._on_support_click()

    def _handle_about(self) -> None:
        if self._on_about_click:
            self._on_about_click()
