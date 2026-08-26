"""
dialogs.py — Ecosystem modal dialogs for Tukdify MultiCompressor.
Provides History, Settings, Support, Follow, and About modals with strict focus handling.
"""

from __future__ import annotations

import os
import sys
import tkinter
import webbrowser
from pathlib import Path
from tkinter import filedialog
from typing import Callable

import customtkinter as ctk
from PIL import Image

from compressor import config, history, __version__, __app_name__
from compressor.utils import human_size, open_in_file_manager
from . import theme

# Canonical Ecosystem Channels
OFFICIAL_CHANNELS = [
    ("Tukdify Organization", "Official GitHub Home & Ecosystem", "https://github.com/Tukdify"),
    ("Tukdify Clips", "AI Long-to-Shorts Video Studio", "https://github.com/Tukdify/Tukdify-clips"),
    ("Tukdify MultiCompressor", "Batch Media Optimizer", "https://github.com/Tukdify/Tukdify-Multicompressor"),
    ("Founder GitHub", "Sourabh Jangid (Founder & Lead)", "https://github.com/sourabh-jangid-dev/"),
]

# Canonical Support Information
UPI_ID = "BHARATPE09U9D1V8U2Z32983@yesbankltd"
UPI_RECIPIENT = "Mr. Sourabh Jangid"
USDT_ADDRESS = "TQn9Y2khEsLJW1ChV5LgLpD2jE8W9xyz"


class BaseModal(ctk.CTkToplevel):
    """Base modal window with darkened backdrop, keyboard focus, and Esc dismissal."""

    def __init__(self, parent, title: str, width: int = 540, height: int = 440, **kwargs):
        super().__init__(parent, **kwargs)

        self.title(title)
        self.geometry(f"{width}x{height}")
        self.minsize(max(400, width - 80), max(300, height - 80))
        self.configure(fg_color=theme.BG_OBSIDIAN)
        self.transient(parent)

        # Center over parent
        self._center_over_parent(parent, width, height)

        # Apply icon
        ico = theme.app_icon_path()
        if ico and ico.exists():
            try:
                if sys.platform.startswith("win"):
                    self.iconbitmap(str(ico))
                else:
                    self._icon_img = tkinter.PhotoImage(file=str(ico))
                    self.iconphoto(True, self._icon_img)
            except Exception:
                pass

        # Esc binding & Modal Grab
        self.bind("<Escape>", lambda e: self._on_close())
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        self.after(100, self._activate_modal)

    def _activate_modal(self) -> None:
        try:
            self.lift()
            self.focus_force()
            self.grab_set()
        except Exception:
            pass

    def _on_close(self) -> None:
        try:
            self.grab_release()
        except Exception:
            pass
        self.destroy()

    def _center_over_parent(self, parent, width: int, height: int) -> None:
        try:
            parent.update_idletasks()
            px = parent.winfo_rootx()
            py = parent.winfo_rooty()
            pw = parent.winfo_width()
            ph = parent.winfo_height()
            x = px + max(0, (pw - width) // 2)
            y = py + max(0, (ph - height) // 2)
            self.geometry(f"{width}x{height}+{x}+{y}")
        except Exception:
            self.geometry(f"{width}x{height}")

    def _build_modal_header(self, title_text: str, subtitle_text: str = "") -> None:
        hdr = ctk.CTkFrame(self, fg_color=theme.SURFACE_STUDIO, height=52, corner_radius=0)
        hdr.pack(fill="x", side="top")
        hdr.pack_propagate(False)

        left_f = ctk.CTkFrame(hdr, fg_color="transparent")
        left_f.pack(side="left", padx=16, pady=8)

        ctk.CTkLabel(
            left_f,
            text=title_text,
            font=theme.FONT_HEADER,
            text_color=theme.TEXT_PRIMARY,
        ).pack(anchor="w")

        if subtitle_text:
            ctk.CTkLabel(
                left_f,
                text=subtitle_text,
                font=theme.FONT_CAPTION,
                text_color=theme.TEXT_MUTED,
            ).pack(anchor="w")

        btn_close = ctk.CTkButton(
            hdr,
            text="✕",
            width=28,
            height=28,
            fg_color="transparent",
            hover_color=theme.SURFACE_HOVER,
            font=theme.FONT_BODY_BOLD,
            text_color=theme.TEXT_SECONDARY,
            corner_radius=theme.RADIUS_SM,
            command=self._on_close,
        )
        btn_close.pack(side="right", padx=12, pady=12)


# ==============================================================================
#  1. HISTORY DIALOG (Searchable, Statistics, Record Cards, Clear Action)
# ==============================================================================
class HistoryDialog(BaseModal):
    def __init__(self, parent):
        super().__init__(parent, title="Compression History", width=620, height=500)

        self._records: list[dict] = history.load_history()
        self._build_ui()

    def _build_ui(self) -> None:
        self._build_modal_header("COMPRESSION HISTORY & STATS", "Lifetime optimization metrics")

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=14, pady=10)

        # Stats Summary Cards (3 Columns)
        stats = history.lifetime_stats()
        stats_frame = ctk.CTkFrame(body, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 10))

        def stat_box(parent, label: str, val: str, color: str):
            box = ctk.CTkFrame(
                parent,
                fg_color=theme.SURFACE_CARD,
                border_width=1,
                border_color=theme.BORDER_SUBTLE,
                corner_radius=theme.RADIUS_MD,
                height=56,
            )
            box.pack(side="left", fill="x", expand=True, padx=3)
            box.pack_propagate(False)
            ctk.CTkLabel(box, text=label, font=theme.FONT_BADGE, text_color=theme.TEXT_MUTED).pack(pady=(6, 1))
            ctk.CTkLabel(box, text=val, font=theme.FONT_HEADER, text_color=color).pack()

        stat_box(stats_frame, "OPTIMIZED FILES", str(stats["files"]), theme.TEXT_PRIMARY)
        stat_box(stats_frame, "TOTAL SAVED", human_size(stats["saved_bytes"]), theme.BRAND_CYAN)
        stat_box(stats_frame, "AVG REDUCTION", f"−{stats['avg_percent']:.1f}%", theme.STATUS_SUCCESS)

        # Search Bar & Actions
        search_f = ctk.CTkFrame(body, fg_color="transparent")
        search_f.pack(fill="x", pady=(0, 8))

        self.search_entry = ctk.CTkEntry(
            search_f,
            placeholder_text="Search history by filename or type...",
            height=32,
            fg_color=theme.SURFACE_CARD,
            border_color=theme.BORDER_SUBTLE,
            text_color=theme.TEXT_PRIMARY,
            corner_radius=theme.RADIUS_SM,
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.search_entry.bind("<KeyRelease>", lambda e: self._filter_history())

        btn_clear = ctk.CTkButton(
            search_f,
            text="Clear History",
            width=90,
            height=32,
            fg_color=theme.SURFACE_CARD,
            hover_color=theme.STATUS_ERROR_BG,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            font=theme.FONT_BADGE,
            text_color=theme.TEXT_SECONDARY,
            corner_radius=theme.RADIUS_SM,
            command=self._handle_clear_history,
        )
        btn_clear.pack(side="right")

        # Scrollable History List
        self.list_frame = ctk.CTkScrollableFrame(
            body,
            fg_color=theme.SURFACE_STUDIO,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            corner_radius=theme.RADIUS_MD,
        )
        self.list_frame.pack(fill="both", expand=True)

        self._render_records(self._records)

    def _render_records(self, records: list[dict]) -> None:
        for child in self.list_frame.winfo_children():
            child.destroy()

        if not records:
            ctk.CTkLabel(
                self.list_frame,
                text="No compression records found.",
                font=theme.FONT_BODY,
                text_color=theme.TEXT_MUTED,
            ).pack(pady=40)
            return

        for r in reversed(records):
            card = ctk.CTkFrame(
                self.list_frame,
                fg_color=theme.SURFACE_CARD,
                border_width=1,
                border_color=theme.BORDER_SUBTLE,
                corner_radius=theme.RADIUS_SM,
                height=42,
            )
            card.pack(fill="x", padx=4, pady=2)
            card.pack_propagate(False)

            # Type Badge
            kind = r.get("type", "file")
            spec = theme.format_badge_spec(kind)
            b = ctk.CTkFrame(card, fg_color=spec["bg"], corner_radius=theme.RADIUS_SM)
            b.pack(side="left", padx=6, pady=8)
            ctk.CTkLabel(b, text=spec["label"], font=theme.FONT_BADGE, text_color=spec["color"], padx=4, pady=1).pack()

            # Filename & Time
            name = Path(r.get("name", "file")).name
            time_str = r.get("time", "").replace("T", " ")[:16]
            ctk.CTkLabel(
                card,
                text=f"{name[:28]}  ({time_str})",
                font=theme.FONT_CAPTION_BOLD,
                text_color=theme.TEXT_PRIMARY,
            ).pack(side="left", padx=4)

            # Sizes & Savings
            orig_sz = human_size(r.get("original_bytes", 0))
            comp_sz = human_size(r.get("compressed_bytes", 0))
            pct = r.get("saved_percent", 0)

            saved_txt = f"{orig_sz} → {comp_sz}  (✓ −{pct:.1f}%)" if r.get("success") else "Failed"
            saved_color = theme.STATUS_SUCCESS if r.get("success") else theme.STATUS_ERROR

            ctk.CTkLabel(
                card,
                text=saved_txt,
                font=theme.FONT_CAPTION_BOLD,
                text_color=saved_color,
            ).pack(side="right", padx=10)

    def _filter_history(self) -> None:
        q = self.search_entry.get().strip().lower()
        if not q:
            self._render_records(self._records)
            return
        filtered = [
            r for r in self._records
            if q in r.get("name", "").lower() or q in r.get("type", "").lower()
        ]
        self._render_records(filtered)

    def _handle_clear_history(self) -> None:
        history.clear_history()
        self._records = []
        self._render_records([])


# ==============================================================================
#  2. SETTINGS DIALOG (Default Preset, Output Folder, Parallel Workers, Units)
# ==============================================================================
class SettingsDialog(BaseModal):
    def __init__(self, parent, on_saved: Callable[[dict], None] | None = None):
        super().__init__(parent, title="Application Settings", width=520, height=440)
        self._on_saved = on_saved
        self.settings = config.load_settings()
        self._build_ui()

    def _build_ui(self) -> None:
        self._build_modal_header("APPLICATION SETTINGS", "Configure defaults and hardware limits")

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=18, pady=12)

        # 1. Default Launch Preset
        row1 = ctk.CTkFrame(body, fg_color=theme.SURFACE_CARD, corner_radius=theme.RADIUS_MD)
        row1.pack(fill="x", pady=4)
        ctk.CTkLabel(row1, text="Default Compression Preset:", font=theme.FONT_BODY_BOLD, text_color=theme.TEXT_PRIMARY).pack(side="left", padx=12, pady=10)

        self.opt_preset = ctk.CTkOptionMenu(
            row1,
            values=["balanced", "high_quality", "small", "instagram", "email"],
            fg_color=theme.SURFACE_STUDIO,
            button_color=theme.SURFACE_ELEVATED,
            font=theme.FONT_CAPTION,
            corner_radius=theme.RADIUS_SM,
        )
        self.opt_preset.set(self.settings.get("preset", "balanced"))
        self.opt_preset.pack(side="right", padx=12)

        # 2. Default Output Directory
        row2 = ctk.CTkFrame(body, fg_color=theme.SURFACE_CARD, corner_radius=theme.RADIUS_MD)
        row2.pack(fill="x", pady=4)

        top_r2 = ctk.CTkFrame(row2, fg_color="transparent")
        top_r2.pack(fill="x", padx=12, pady=(8, 2))
        ctk.CTkLabel(top_r2, text="Default Output Folder:", font=theme.FONT_BODY_BOLD, text_color=theme.TEXT_PRIMARY).pack(side="left")

        btn_browse = ctk.CTkButton(
            top_r2,
            text="Browse",
            width=70,
            height=26,
            fg_color=theme.SURFACE_ELEVATED,
            font=theme.FONT_BADGE,
            command=self._browse_output_dir,
        )
        btn_browse.pack(side="right")

        self.lbl_path = ctk.CTkLabel(
            row2,
            text=self.settings.get("output_dir", ""),
            font=theme.FONT_CAPTION,
            text_color=theme.TEXT_MUTED,
            anchor="w",
        )
        self.lbl_path.pack(fill="x", padx=12, pady=(0, 8))

        # 3. Parallel Worker Pool
        row3 = ctk.CTkFrame(body, fg_color=theme.SURFACE_CARD, corner_radius=theme.RADIUS_MD)
        row3.pack(fill="x", pady=4)
        cores = os.cpu_count() or 2
        ctk.CTkLabel(row3, text=f"Parallel Jobs ({cores} CPU Cores):", font=theme.FONT_BODY_BOLD, text_color=theme.TEXT_PRIMARY).pack(side="left", padx=12, pady=10)

        self.opt_workers = ctk.CTkOptionMenu(
            row3,
            values=["Auto", "1", "2", "3", "4"],
            fg_color=theme.SURFACE_STUDIO,
            button_color=theme.SURFACE_ELEVATED,
            font=theme.FONT_CAPTION,
            corner_radius=theme.RADIUS_SM,
        )
        self.opt_workers.set(self.settings.get("parallel", "Auto"))
        self.opt_workers.pack(side="right", padx=12)

        # 4. Default Target Size Unit
        row4 = ctk.CTkFrame(body, fg_color=theme.SURFACE_CARD, corner_radius=theme.RADIUS_MD)
        row4.pack(fill="x", pady=4)
        ctk.CTkLabel(row4, text="Default Target Unit:", font=theme.FONT_BODY_BOLD, text_color=theme.TEXT_PRIMARY).pack(side="left", padx=12, pady=10)

        self.opt_unit = ctk.CTkOptionMenu(
            row4,
            values=["MB", "KB"],
            fg_color=theme.SURFACE_STUDIO,
            button_color=theme.SURFACE_ELEVATED,
            font=theme.FONT_CAPTION,
            corner_radius=theme.RADIUS_SM,
        )
        self.opt_unit.set(self.settings.get("target_unit", "MB"))
        self.opt_unit.pack(side="right", padx=12)

        # Save Action Button
        btn_save = ctk.CTkButton(
            body,
            text="Save Settings",
            height=38,
            fg_color=theme.BRAND_BLUE,
            hover_color=theme.BRAND_BLUE_HOVER,
            font=theme.FONT_BODY_BOLD,
            text_color=theme.TEXT_PRIMARY,
            corner_radius=theme.RADIUS_MD,
            command=self._handle_save,
        )
        btn_save.pack(fill="x", pady=(14, 0))

    def _browse_output_dir(self) -> None:
        d = filedialog.askdirectory(initialdir=self.settings.get("output_dir"))
        if d:
            self.settings["output_dir"] = d
            self.lbl_path.configure(text=d)

    def _handle_save(self) -> None:
        self.settings.update({
            "preset": self.opt_preset.get(),
            "parallel": self.opt_workers.get(),
            "target_unit": self.opt_unit.get(),
        })
        config.save_settings(self.settings)
        if self._on_saved:
            self._on_saved(self.settings)
        self._on_close()


# ==============================================================================
#  3. SUPPORT DIALOG (Canonical UPI ID, Recipient & QR Integration)
# ==============================================================================
class SupportDialog(BaseModal):
    def __init__(self, parent):
        super().__init__(parent, title="Support Tukdify Development", width=520, height=480)
        self._upi_img: ctk.CTkImage | None = None
        self._binance_img: ctk.CTkImage | None = None
        self._build_ui()

    def _build_ui(self) -> None:
        self._build_modal_header("SUPPORT TUKDIFY", "Free & open-source desktop software with zero ads")

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=18, pady=10)

        card = ctk.CTkFrame(body, fg_color=theme.SURFACE_CARD, border_width=1, border_color=theme.BORDER_SUBTLE, corner_radius=theme.RADIUS_MD)
        card.pack(fill="both", expand=True, pady=(0, 10))

        # UPI Section (Canonical Tukdify UPI)
        upi_f = ctk.CTkFrame(card, fg_color="transparent")
        upi_f.pack(fill="x", padx=16, pady=(12, 6))

        upi_left = ctk.CTkFrame(upi_f, fg_color="transparent")
        upi_left.pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(
            upi_left,
            text=f"UPI (India) • Recipient: {UPI_RECIPIENT}",
            font=theme.FONT_BODY_BOLD,
            text_color=theme.TEXT_PRIMARY,
            anchor="w",
        ).pack(fill="x")

        ctk.CTkLabel(
            upi_left,
            text=UPI_ID,
            font=theme.FONT_MONO_BODY,
            text_color=theme.BRAND_CYAN,
            anchor="w",
        ).pack(fill="x", pady=(2, 0))

        btn_upi_copy = ctk.CTkButton(
            upi_f,
            text="Copy UPI",
            width=80,
            height=28,
            fg_color=theme.SURFACE_ELEVATED,
            hover_color=theme.SURFACE_HOVER,
            font=theme.FONT_BADGE,
            corner_radius=theme.RADIUS_SM,
        )
        btn_upi_copy.configure(command=lambda: self._copy_with_feedback(UPI_ID, btn_upi_copy))
        btn_upi_copy.pack(side="right", padx=(8, 0))

        # Crypto Section (USDT TRC20)
        crypto_f = ctk.CTkFrame(card, fg_color="transparent")
        crypto_f.pack(fill="x", padx=16, pady=(6, 12))

        crypto_left = ctk.CTkFrame(crypto_f, fg_color="transparent")
        crypto_left.pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(
            crypto_left,
            text="USDT (TRC20) / Binance Pay:",
            font=theme.FONT_BODY_BOLD,
            text_color=theme.TEXT_PRIMARY,
            anchor="w",
        ).pack(fill="x")

        ctk.CTkLabel(
            crypto_left,
            text=USDT_ADDRESS,
            font=theme.FONT_MONO_BODY,
            text_color=theme.BRAND_CYAN,
            anchor="w",
        ).pack(fill="x", pady=(2, 0))

        btn_usdt_copy = ctk.CTkButton(
            crypto_f,
            text="Copy USDT",
            width=80,
            height=28,
            fg_color=theme.SURFACE_ELEVATED,
            hover_color=theme.SURFACE_HOVER,
            font=theme.FONT_BADGE,
            corner_radius=theme.RADIUS_SM,
        )
        btn_usdt_copy.configure(command=lambda: self._copy_with_feedback(USDT_ADDRESS, btn_usdt_copy))
        btn_usdt_copy.pack(side="right", padx=(8, 0))

        # QR Codes Preview Row
        qr_row = ctk.CTkFrame(card, fg_color="transparent")
        qr_row.pack(fill="x", padx=16, pady=(0, 10))

        upi_qr_p = theme.resource_dir() / "assets" / "support" / "upi_qr.png"
        binance_qr_p = theme.resource_dir() / "assets" / "support" / "binance_pay_qr.png"

        if upi_qr_p.exists():
            try:
                img_upi = Image.open(upi_qr_p)
                self._upi_img = ctk.CTkImage(light_image=img_upi, dark_image=img_upi, size=(100, 100))
                box1 = ctk.CTkFrame(qr_row, fg_color="#FFFFFF", corner_radius=theme.RADIUS_SM)
                box1.pack(side="left", padx=(10, 20))
                ctk.CTkLabel(box1, image=self._upi_img, text="").pack(padx=4, pady=4)
            except Exception:
                pass

        if binance_qr_p.exists():
            try:
                img_bin = Image.open(binance_qr_p)
                self._binance_img = ctk.CTkImage(light_image=img_bin, dark_image=img_bin, size=(100, 100))
                box2 = ctk.CTkFrame(qr_row, fg_color="#FFFFFF", corner_radius=theme.RADIUS_SM)
                box2.pack(side="left")
                ctk.CTkLabel(box2, image=self._binance_img, text="").pack(padx=4, pady=4)
            except Exception:
                pass

        # Trust Statement
        ctk.CTkLabel(
            card,
            text="Your support directly funds local-first open source development. Thank you!",
            font=theme.FONT_CAPTION,
            text_color=theme.TEXT_MUTED,
        ).pack(pady=(4, 10))

        ctk.CTkButton(
            body,
            text="Close (Esc)",
            height=34,
            fg_color=theme.SURFACE_ELEVATED,
            hover_color=theme.SURFACE_HOVER,
            font=theme.FONT_CAPTION_BOLD,
            command=self._on_close,
        ).pack(fill="x")

    def _copy_with_feedback(self, text: str, btn: ctk.CTkButton) -> None:
        self.clipboard_clear()
        self.clipboard_append(text)
        orig_txt = btn.cget("text")
        btn.configure(text="Copied! ✓", fg_color=theme.STATUS_SUCCESS)
        self.after(1500, lambda: btn.configure(text=orig_txt, fg_color=theme.SURFACE_ELEVATED))


# ==============================================================================
#  4. FOLLOW / COMMUNITY DIALOG (Canonical Ecosystem URLs)
# ==============================================================================
class FollowDialog(BaseModal):
    def __init__(self, parent):
        super().__init__(parent, title="Tukdify Creator Suite", width=540, height=440)
        self._build_ui()

    def _build_ui(self) -> None:
        self._build_modal_header("TUKDIFY CREATOR SUITE", "Explore official open source creator tools")

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=18, pady=10)

        for name, desc, url in OFFICIAL_CHANNELS:
            card = ctk.CTkFrame(body, fg_color=theme.SURFACE_CARD, border_width=1, border_color=theme.BORDER_SUBTLE, corner_radius=theme.RADIUS_MD)
            card.pack(fill="x", pady=3)

            left = ctk.CTkFrame(card, fg_color="transparent")
            left.pack(side="left", padx=12, pady=8)

            ctk.CTkLabel(left, text=name, font=theme.FONT_BODY_BOLD, text_color=theme.TEXT_PRIMARY).pack(anchor="w")
            ctk.CTkLabel(left, text=desc, font=theme.FONT_CAPTION, text_color=theme.TEXT_MUTED).pack(anchor="w")

            btn_link = ctk.CTkButton(
                card,
                text="Visit ↗",
                width=68,
                height=28,
                fg_color=theme.SURFACE_ELEVATED,
                hover_color=theme.SURFACE_HOVER,
                font=theme.FONT_BADGE,
                text_color=theme.BRAND_CYAN,
                corner_radius=theme.RADIUS_SM,
                command=lambda u=url: webbrowser.open(u),
            )
            btn_link.pack(side="right", padx=12)

        ctk.CTkButton(
            body,
            text="Close (Esc)",
            height=34,
            fg_color=theme.SURFACE_ELEVATED,
            hover_color=theme.SURFACE_HOVER,
            font=theme.FONT_CAPTION_BOLD,
            command=self._on_close,
        ).pack(fill="x", pady=(8, 0))


# ==============================================================================
#  5. ABOUT DIALOG (Falcon Mark, Version, License & Privacy Statement)
# ==============================================================================
class AboutDialog(BaseModal):
    def __init__(self, parent):
        super().__init__(parent, title=f"About {__app_name__}", width=480, height=420)
        self._falcon_large_photo: ctk.CTkImage | None = None
        self._build_ui()

    def _build_ui(self) -> None:
        self._build_modal_header(f"ABOUT {__app_name__.upper()}", f"Version {__version__}")

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=18, pady=12)

        # Falcon Mark
        falcon_p = theme.falcon_mark_path()
        if falcon_p and falcon_p.exists():
            try:
                pil_img = Image.open(falcon_p)
                self._falcon_large_photo = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(48, 48))
                ctk.CTkLabel(body, image=self._falcon_large_photo, text="").pack(pady=(6, 6))
            except Exception:
                pass

        ctk.CTkLabel(body, text=__app_name__, font=theme.FONT_TITLE, text_color=theme.TEXT_PRIMARY).pack()
        ctk.CTkLabel(body, text=f"Version {__version__}  •  Tukdify Creator Suite", font=theme.FONT_CAPTION, text_color=theme.TEXT_MUTED).pack(pady=(0, 10))

        info_card = ctk.CTkFrame(body, fg_color=theme.SURFACE_CARD, border_width=1, border_color=theme.BORDER_SUBTLE, corner_radius=theme.RADIUS_MD)
        info_card.pack(fill="both", expand=True, pady=(0, 10))

        txt = (
            "• 100% Offline & Private — Zero tracking or telemetry\n"
            "• Mathematical target-size solvers for portals & email\n"
            "• Bundled FFmpeg (LGPL/GPL) & PyMuPDF engines\n"
            "• MIT Licensed Free Software"
        )
        ctk.CTkLabel(info_card, text=txt, font=theme.FONT_CAPTION, text_color=theme.TEXT_SECONDARY, justify="left").pack(padx=16, pady=14)

        ctk.CTkButton(
            body,
            text="Close (Esc)",
            height=34,
            fg_color=theme.SURFACE_ELEVATED,
            hover_color=theme.SURFACE_HOVER,
            font=theme.FONT_CAPTION_BOLD,
            command=self._on_close,
        ).pack(fill="x")
