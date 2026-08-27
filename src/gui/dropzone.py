"""
dropzone.py — Hero dropzone canvas empty state for Tukdify MultiCompressor.
Provides an inviting drag-and-drop landing area with compact format badges and browse buttons.
"""

from __future__ import annotations

from collections.abc import Callable

import customtkinter as ctk
from PIL import Image

from . import theme


class HeroDropzone(ctk.CTkFrame):
    """Large, inviting dropzone canvas displayed when no media is queued."""

    def __init__(
        self,
        parent,
        on_add_files: Callable[[], None] | None = None,
        on_add_folder: Callable[[], None] | None = None,
        **kwargs,
    ):
        super().__init__(
            parent,
            fg_color=theme.SURFACE_STUDIO,
            corner_radius=theme.RADIUS_LG,
            border_width=2,
            border_color=theme.BORDER_SUBTLE,
            **kwargs,
        )
        self._on_add_files = on_add_files
        self._on_add_folder = on_add_folder
        self._falcon_photo: ctk.CTkImage | None = None

        self._build_dropzone()

    def _build_dropzone(self) -> None:
        center_box = ctk.CTkFrame(self, fg_color="transparent")
        center_box.place(relx=0.5, rely=0.5, anchor="center")

        # Canonical Transparent Falcon Mark (48px)
        falcon_p = theme.resource_dir() / "assets" / "branding" / "tukdify_falcon_256.png"
        if not falcon_p.exists():
            falcon_p = theme.falcon_mark_path()

        if falcon_p and falcon_p.exists():
            try:
                pil_img = Image.open(falcon_p)
                self._falcon_photo = ctk.CTkImage(
                    light_image=pil_img, dark_image=pil_img, size=(48, 48)
                )
                icon_lbl = ctk.CTkLabel(
                    center_box, image=self._falcon_photo, text=""
                )
                icon_lbl.pack(pady=(0, 14))
            except Exception:
                pass

        # Main Headline
        headline_lbl = ctk.CTkLabel(
            center_box,
            text="Drop Media Files or Folders Here",
            font=theme.FONT_TITLE,
            text_color=theme.TEXT_PRIMARY,
        )
        headline_lbl.pack(pady=(0, 6))

        # Subtitle
        sub_lbl = ctk.CTkLabel(
            center_box,
            text="Batch compress videos, photos, audio tracks, PDFs & archives",
            font=theme.FONT_BODY,
            text_color=theme.TEXT_SECONDARY,
        )
        sub_lbl.pack(pady=(0, 18))

        # Action Buttons Row
        btn_row = ctk.CTkFrame(center_box, fg_color="transparent")
        btn_row.pack(pady=(0, 20))

        self.btn_browse_files = ctk.CTkButton(
            btn_row,
            text="+ Add Files",
            width=136,
            height=36,
            fg_color=theme.BRAND_BLUE,
            hover_color=theme.BRAND_BLUE_HOVER,
            font=theme.FONT_BODY_BOLD,
            text_color=theme.TEXT_PRIMARY,
            corner_radius=theme.RADIUS_MD,
            cursor="hand2",
            command=self._handle_add_files,
        )
        self.btn_browse_files.pack(side="left", padx=6)

        self.btn_browse_folder = ctk.CTkButton(
            btn_row,
            text="+ Add Folder",
            width=136,
            height=36,
            fg_color=theme.SURFACE_CARD,
            hover_color=theme.SURFACE_HOVER,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            font=theme.FONT_BODY_BOLD,
            text_color=theme.TEXT_PRIMARY,
            corner_radius=theme.RADIUS_MD,
            cursor="hand2",
            command=self._handle_add_folder,
        )
        self.btn_browse_folder.pack(side="left", padx=6)

        # Compact Format Badges (Non-clipping, wrap-safe layout)
        format_box = ctk.CTkFrame(center_box, fg_color="transparent")
        format_box.pack(pady=(0, 18))

        badges = [
            ("video", "VIDEO (4K/HD)"),
            ("image", "IMAGE (RAW/HEIC)"),
            ("audio", "AUDIO"),
            ("pdf",   "PDF"),
            ("archive","7Z / ZIP"),
        ]

        for kind, label in badges:
            spec = theme.format_badge_spec(kind)
            b_frame = ctk.CTkFrame(
                format_box,
                fg_color=spec["bg"],
                border_width=1,
                border_color=spec["color"],
                corner_radius=theme.RADIUS_SM,
            )
            b_frame.pack(side="left", padx=3, pady=2)
            ctk.CTkLabel(
                b_frame,
                text=label,
                font=theme.FONT_BADGE,
                text_color=spec["color"],
                padx=6,
                pady=3,
            ).pack()

        # Privacy Trust Statement
        privacy_lbl = ctk.CTkLabel(
            center_box,
            text="100% Offline • Zero Telemetry • Files never leave your PC",
            font=theme.FONT_CAPTION,
            text_color=theme.TEXT_MUTED,
        )
        privacy_lbl.pack()

    def set_hover_highlight(self, active: bool) -> None:
        """Update border color on drag-over."""
        self.configure(
            border_color=theme.BORDER_CYAN if active else theme.BORDER_SUBTLE
        )

    def _handle_add_files(self) -> None:
        if self._on_add_files:
            self._on_add_files()

    def _handle_add_folder(self) -> None:
        if self._on_add_folder:
            self._on_add_folder()
