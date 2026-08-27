"""
studio.py — Left control studio panel for Tukdify MultiCompressor.
Houses procedural controls: Ingestion, Mode switcher, Preset cards, Target-Size solver,
Output destination, Collapsible Advanced Tuning, and Execution Deck.
"""

from __future__ import annotations

import os
from collections.abc import Callable
from pathlib import Path

import customtkinter as ctk

from compressor.presets import DEFAULT_PRESET, Preset, make_custom_preset

from . import theme


class StudioPanel(ctk.CTkScrollableFrame):
    """Procedural 400px studio control panel with smooth vertical scrolling."""

    def __init__(
        self,
        parent,
        on_add_files: Callable[[], None] | None = None,
        on_add_folder: Callable[[], None] | None = None,
        on_change_output: Callable[[], None] | None = None,
        on_open_output: Callable[[], None] | None = None,
        on_start_compression: Callable[[], None] | None = None,
        on_stop_compression: Callable[[], None] | None = None,
        initial_output_dir: str = "",
        initial_preset: str = DEFAULT_PRESET,
        initial_mode: str = "presets",
        initial_target_val: float = 25,
        initial_target_unit: str = "MB",
        initial_parallel: str = "Auto",
        **kwargs,
    ):
        super().__init__(
            parent,
            fg_color=theme.SURFACE_STUDIO,
            corner_radius=0,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            width=390,
            **kwargs,
        )

        self._on_add_files = on_add_files
        self._on_add_folder = on_add_folder
        self._on_change_output = on_change_output
        self._on_open_output = on_open_output
        self._on_start_compression = on_start_compression
        self._on_stop_compression = on_stop_compression

        # State
        self.mode = initial_mode  # "presets" | "target"
        self.preset_key = initial_preset
        self.output_dir = initial_output_dir or str(Path.home() / "Downloads" / "Compressed")
        self.target_val = initial_target_val
        self.target_unit = initial_target_unit
        self.parallel_choice = initial_parallel
        self.advanced_expanded = False

        self._build_panel()

    def _build_panel(self) -> None:
        # ---- 1. Ingestion Actions ----
        self._build_section_header("1. Ingestion")
        ingest_frame = ctk.CTkFrame(self, fg_color="transparent")
        ingest_frame.pack(fill="x", padx=10, pady=(0, 10))

        btn_files = ctk.CTkButton(
            ingest_frame,
            text="+ Add Files",
            height=34,
            fg_color=theme.SURFACE_CARD,
            hover_color=theme.SURFACE_HOVER,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            font=theme.FONT_BODY_BOLD,
            text_color=theme.TEXT_PRIMARY,
            corner_radius=theme.RADIUS_MD,
            cursor="hand2",
            command=self._handle_add_files,
        )
        btn_files.pack(side="left", fill="x", expand=True, padx=(0, 4))

        btn_folder = ctk.CTkButton(
            ingest_frame,
            text="+ Add Folder",
            height=34,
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
        btn_folder.pack(side="left", fill="x", expand=True, padx=(4, 0))

        # ---- 2. Compression Mode Selector ----
        self._build_section_header("2. Compression Mode")
        mode_frame = ctk.CTkFrame(
            self,
            fg_color=theme.SURFACE_CARD,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            corner_radius=theme.RADIUS_MD,
            height=36,
        )
        mode_frame.pack(fill="x", padx=10, pady=(0, 10))

        self.btn_mode_presets = ctk.CTkButton(
            mode_frame,
            text="Quick Presets",
            height=28,
            fg_color=theme.BRAND_BLUE if self.mode == "presets" else "transparent",
            hover_color=theme.BRAND_BLUE_HOVER if self.mode == "presets" else theme.SURFACE_HOVER,
            font=theme.FONT_BODY_BOLD,
            text_color=theme.TEXT_PRIMARY if self.mode == "presets" else theme.TEXT_SECONDARY,
            corner_radius=theme.RADIUS_SM,
            cursor="hand2",
            command=lambda: self._set_mode("presets"),
        )
        self.btn_mode_presets.pack(side="left", fill="x", expand=True, padx=3, pady=3)

        self.btn_mode_target = ctk.CTkButton(
            mode_frame,
            text="Target Size",
            height=28,
            fg_color=theme.BRAND_BLUE if self.mode == "target" else "transparent",
            hover_color=theme.BRAND_BLUE_HOVER if self.mode == "target" else theme.SURFACE_HOVER,
            font=theme.FONT_BODY_BOLD,
            text_color=theme.TEXT_PRIMARY if self.mode == "target" else theme.TEXT_SECONDARY,
            corner_radius=theme.RADIUS_SM,
            cursor="hand2",
            command=lambda: self._set_mode("target"),
        )
        self.btn_mode_target.pack(side="left", fill="x", expand=True, padx=3, pady=3)

        # ---- 3. Contextual Control Well (Presets OR Target Size) ----
        self.well_container = ctk.CTkFrame(self, fg_color="transparent")
        self.well_container.pack(fill="x", padx=10, pady=(0, 10))
        self._render_contextual_well()

        # ---- 4. Output Destination Path ----
        self._build_section_header("3. Output Destination")
        out_box = ctk.CTkFrame(
            self,
            fg_color=theme.SURFACE_CARD,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            corner_radius=theme.RADIUS_MD,
        )
        out_box.pack(fill="x", padx=10, pady=(0, 10))

        out_top = ctk.CTkFrame(out_box, fg_color="transparent")
        out_top.pack(fill="x", padx=8, pady=(6, 2))

        self.lbl_output_path = ctk.CTkLabel(
            out_top,
            text=self._short_path(self.output_dir),
            font=theme.FONT_CAPTION,
            text_color=theme.TEXT_MUTED,
            anchor="w",
        )
        self.lbl_output_path.pack(side="left", fill="x", expand=True)

        btn_change = ctk.CTkButton(
            out_top,
            text="Change",
            width=58,
            height=24,
            fg_color=theme.SURFACE_ELEVATED,
            hover_color=theme.SURFACE_HOVER,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            font=theme.FONT_BADGE,
            text_color=theme.TEXT_PRIMARY,
            corner_radius=theme.RADIUS_SM,
            cursor="hand2",
            command=self._handle_change_output,
        )
        btn_change.pack(side="right", padx=(4, 0))

        btn_reveal = ctk.CTkButton(
            out_box,
            text="Open Folder ↗",
            height=24,
            fg_color="transparent",
            hover_color=theme.SURFACE_HOVER,
            font=theme.FONT_CAPTION,
            text_color=theme.BRAND_CYAN,
            cursor="hand2",
            command=self._handle_open_output,
        )
        btn_reveal.pack(fill="x", padx=8, pady=(0, 4))

        # ---- 5. Collapsible Advanced Tuning Drawer ----
        self.adv_toggle_btn = ctk.CTkButton(
            self,
            text="▸  Advanced Tuning (CRF, DPI, Hardware)",
            height=28,
            fg_color="transparent",
            hover_color=theme.SURFACE_CARD,
            font=theme.FONT_CAPTION_BOLD,
            text_color=theme.TEXT_SECONDARY,
            anchor="w",
            cursor="hand2",
            command=self._toggle_advanced,
        )
        self.adv_toggle_btn.pack(fill="x", padx=10, pady=(0, 4))

        self.adv_drawer = ctk.CTkFrame(
            self,
            fg_color=theme.SURFACE_CARD,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            corner_radius=theme.RADIUS_MD,
        )
        self._build_advanced_drawer(self.adv_drawer)

        # ---- 6. Execution Deck ----
        deck_frame = ctk.CTkFrame(self, fg_color="transparent")
        deck_frame.pack(fill="x", padx=10, pady=(8, 8))

        self.btn_compress_all = ctk.CTkButton(
            deck_frame,
            text="Compress All",
            height=46,
            fg_color=theme.BRAND_BLUE,
            hover_color=theme.BRAND_BLUE_HOVER,
            font=theme.FONT_CTA,
            text_color=theme.TEXT_PRIMARY,
            corner_radius=theme.RADIUS_MD,
            cursor="hand2",
            command=self._handle_start_compression,
        )
        self.btn_compress_all.pack(fill="x", pady=(0, 6))

        self.btn_stop = ctk.CTkButton(
            deck_frame,
            text="Stop Execution",
            height=32,
            fg_color=theme.STATUS_ERROR_BG,
            hover_color=theme.STATUS_ERROR,
            border_width=1,
            border_color=theme.STATUS_ERROR,
            font=theme.FONT_BODY_BOLD,
            text_color=theme.TEXT_PRIMARY,
            corner_radius=theme.RADIUS_MD,
            state="disabled",
            cursor="hand2",
            command=self._handle_stop_compression,
        )
        self.btn_stop.pack(fill="x")

    # =========================================================================
    #  CONTEXTUAL WELL RENDERING (Presets vs Target Size)
    # =========================================================================
    def _render_contextual_well(self) -> None:
        for child in self.well_container.winfo_children():
            child.destroy()

        if self.mode == "presets":
            self._render_preset_cards()
        else:
            self._render_target_size_well()

    def _render_preset_cards(self) -> None:
        presets_data = [
            ("balanced", "Balanced (Recommended)", "1080p · CRF 24 · 80% Q (Everyday safe balance)"),
            ("high_quality", "High Quality", "4K/2K Master · CRF 20 · 90% Q (Pro archiving)"),
            ("small", "Small Size", "720p · CRF 28 · 65% Q (Fast web sharing)"),
            ("instagram", "Social / Instagram", "1080p Crisp Feed (Tuned for social videos)"),
            ("email", "Email / WhatsApp", "Ultra-compact (<25MB tuned attachment)"),
        ]

        for key, name, desc in presets_data:
            is_active = (key == self.preset_key)
            card = ctk.CTkFrame(
                self.well_container,
                fg_color=theme.SURFACE_HOVER if is_active else theme.SURFACE_CARD,
                border_width=1,
                border_color=theme.BORDER_ACTIVE if is_active else theme.BORDER_SUBTLE,
                corner_radius=theme.RADIUS_MD,
                height=48,
                cursor="hand2",
            )
            card.pack(fill="x", pady=2)
            card.pack_propagate(False)

            # Title Row
            t_row = ctk.CTkFrame(card, fg_color="transparent", cursor="hand2")
            t_row.pack(fill="x", padx=8, pady=(4, 0))

            indicator = "✓  " if is_active else "○  "
            lbl_title = ctk.CTkLabel(
                t_row,
                text=f"{indicator}{name}",
                font=theme.FONT_SUBHEADER,
                text_color=theme.TEXT_PRIMARY if is_active else theme.TEXT_SECONDARY,
                anchor="w",
                cursor="hand2",
            )
            lbl_title.pack(side="left")

            # Description Subline
            lbl_desc = ctk.CTkLabel(
                card,
                text=desc,
                font=theme.FONT_CAPTION,
                text_color=theme.BRAND_CYAN if is_active else theme.TEXT_MUTED,
                anchor="w",
                cursor="hand2",
            )
            lbl_desc.pack(fill="x", padx=8, pady=(0, 4))

            # Bind whole-card click & hover across card and all child widgets
            def on_card_click(event, k=key):
                self._select_preset(k)

            def on_card_enter(event, c=card, active=is_active):
                if not active:
                    c.configure(border_color=theme.BORDER_HOVER, fg_color=theme.SURFACE_HOVER)

            def on_card_leave(event, c=card, active=is_active):
                if not active:
                    c.configure(border_color=theme.BORDER_SUBTLE, fg_color=theme.SURFACE_CARD)

            for w in [card, t_row, lbl_title, lbl_desc]:
                w.bind("<Button-1>", on_card_click)
                w.bind("<Enter>", on_card_enter)
                w.bind("<Leave>", on_card_leave)

    def _render_target_size_well(self) -> None:
        well_box = ctk.CTkFrame(
            self.well_container,
            fg_color=theme.SURFACE_CARD,
            border_width=1,
            border_color=theme.BORDER_ACTIVE,
            corner_radius=theme.RADIUS_MD,
        )
        well_box.pack(fill="x", pady=2)

        # Header Info
        header_row = ctk.CTkFrame(well_box, fg_color="transparent")
        header_row.pack(fill="x", padx=8, pady=(8, 4))
        ctk.CTkLabel(
            header_row,
            text="Fit Output Files Under:",
            font=theme.FONT_BODY_BOLD,
            text_color=theme.TEXT_PRIMARY,
        ).pack(side="left")

        # Active solver pill
        solver_pill = ctk.CTkFrame(
            header_row,
            fg_color=theme.BRAND_CYAN_BG,
            border_width=1,
            border_color=theme.BRAND_CYAN,
            corner_radius=theme.RADIUS_SM,
        )
        solver_pill.pack(side="right")
        ctk.CTkLabel(
            solver_pill,
            text="SOLVER ACTIVE",
            font=theme.FONT_BADGE,
            text_color=theme.BRAND_CYAN,
            padx=5,
            pady=1,
        ).pack()

        # Numeric Input + Unit Toggle Row
        input_row = ctk.CTkFrame(well_box, fg_color="transparent")
        input_row.pack(fill="x", padx=8, pady=(0, 8))

        self.entry_target = ctk.CTkEntry(
            input_row,
            width=110,
            height=34,
            font=theme.FONT_HEADER,
            text_color=theme.TEXT_PRIMARY,
            fg_color=theme.SURFACE_STUDIO,
            border_color=theme.BORDER_SUBTLE,
            corner_radius=theme.RADIUS_SM,
        )
        self.entry_target.insert(0, str(int(self.target_val) if self.target_val == int(self.target_val) else self.target_val))
        self.entry_target.pack(side="left", padx=(0, 6))

        # Unit Buttons (KB vs MB)
        unit_frame = ctk.CTkFrame(
            input_row,
            fg_color=theme.SURFACE_STUDIO,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            corner_radius=theme.RADIUS_SM,
            height=34,
        )
        unit_frame.pack(side="left", fill="x", expand=True)

        self.btn_unit_kb = ctk.CTkButton(
            unit_frame,
            text="KB",
            width=46,
            height=26,
            fg_color=theme.BRAND_BLUE if self.target_unit == "KB" else "transparent",
            hover_color=theme.BRAND_BLUE_HOVER if self.target_unit == "KB" else theme.SURFACE_HOVER,
            font=theme.FONT_CAPTION_BOLD,
            text_color=theme.TEXT_PRIMARY if self.target_unit == "KB" else theme.TEXT_MUTED,
            corner_radius=theme.RADIUS_SM,
            cursor="hand2",
            command=lambda: self._set_target_unit("KB"),
        )
        self.btn_unit_kb.pack(side="left", padx=2, pady=3)

        self.btn_unit_mb = ctk.CTkButton(
            unit_frame,
            text="MB",
            width=46,
            height=26,
            fg_color=theme.BRAND_BLUE if self.target_unit == "MB" else "transparent",
            hover_color=theme.BRAND_BLUE_HOVER if self.target_unit == "MB" else theme.SURFACE_HOVER,
            font=theme.FONT_CAPTION_BOLD,
            text_color=theme.TEXT_PRIMARY if self.target_unit == "MB" else theme.TEXT_MUTED,
            corner_radius=theme.RADIUS_SM,
            cursor="hand2",
            command=lambda: self._set_target_unit("MB"),
        )
        self.btn_unit_mb.pack(side="left", padx=2, pady=3)

        # Quick Presets Buttons (Grid 2x2)
        ctk.CTkLabel(
            well_box,
            text="Quick Limits:",
            font=theme.FONT_CAPTION_BOLD,
            text_color=theme.TEXT_SECONDARY,
            anchor="w",
        ).pack(fill="x", padx=8, pady=(2, 3))

        q_grid = ctk.CTkFrame(well_box, fg_color="transparent")
        q_grid.pack(fill="x", padx=8, pady=(0, 8))

        shortcuts = [
            ("Govt Form (50 KB)", 50, "KB"),
            ("Email Limit (25 MB)", 25, "MB"),
            ("Discord (8 MB)", 8, "MB"),
            ("Scanned PDF (500 KB)", 500, "KB"),
        ]

        for idx, (label, val, unit) in enumerate(shortcuts):
            r = idx // 2
            c = idx % 2
            btn = ctk.CTkButton(
                q_grid,
                text=label,
                height=24,
                fg_color=theme.SURFACE_STUDIO,
                hover_color=theme.SURFACE_HOVER,
                border_width=1,
                border_color=theme.BORDER_SUBTLE,
                font=theme.FONT_BADGE,
                text_color=theme.TEXT_SECONDARY,
                corner_radius=theme.RADIUS_SM,
                cursor="hand2",
                command=lambda v=val, u=unit: self._apply_target_shortcut(v, u),
            )
            btn.grid(row=r, column=c, padx=2, pady=2, sticky="ew")
        q_grid.columnconfigure(0, weight=1)
        q_grid.columnconfigure(1, weight=1)

    # =========================================================================
    #  ADVANCED TUNING DRAWER (Progressive Disclosure)
    # =========================================================================
    def _build_advanced_drawer(self, parent: ctk.CTkFrame) -> None:
        def slider_item(label: str, frm: int, to: int, default: int, step: int = 1):
            box = ctk.CTkFrame(parent, fg_color="transparent")
            box.pack(fill="x", padx=8, pady=3)

            top = ctk.CTkFrame(box, fg_color="transparent")
            top.pack(fill="x")
            ctk.CTkLabel(top, text=label, font=theme.FONT_CAPTION, text_color=theme.TEXT_SECONDARY).pack(side="left")
            val_lbl = ctk.CTkLabel(top, text=str(default), font=theme.FONT_CAPTION_BOLD, text_color=theme.TEXT_PRIMARY)
            val_lbl.pack(side="right")

            s = ctk.CTkSlider(
                box,
                from_=frm,
                to=to,
                number_of_steps=(to - frm) // step,
                fg_color=theme.SURFACE_STUDIO,
                progress_color=theme.BRAND_BLUE,
                button_color=theme.TEXT_PRIMARY,
                button_hover_color=theme.BRAND_BLUE_HOVER,
                cursor="hand2",
                command=lambda v, lbl=val_lbl: lbl.configure(text=str(int(v))),
            )
            s.set(default)
            s.pack(fill="x", pady=(2, 0))
            return s

        self.s_crf = slider_item("Video CRF (18 HQ · 24 Bal · 35 Sm)", 18, 35, 24)
        self.s_quality = slider_item("Image Quality (10% Sm · 80% Bal · 100% HQ)", 10, 100, 80, step=5)
        self.s_abitrate = slider_item("Audio Bitrate (kbps)", 64, 256, 128, step=32)

        # Hardware Workers Selector
        cores = os.cpu_count() or 2
        w_box = ctk.CTkFrame(parent, fg_color="transparent")
        w_box.pack(fill="x", padx=8, pady=4)
        ctk.CTkLabel(w_box, text=f"Parallel Jobs ({cores} Cores):", font=theme.FONT_CAPTION, text_color=theme.TEXT_SECONDARY).pack(side="left")

        self.opt_parallel = ctk.CTkOptionMenu(
            w_box,
            width=86,
            height=26,
            values=["Auto", "1", "2", "3", "4"],
            fg_color=theme.SURFACE_STUDIO,
            button_color=theme.SURFACE_ELEVATED,
            button_hover_color=theme.SURFACE_HOVER,
            font=theme.FONT_CAPTION,
            text_color=theme.TEXT_PRIMARY,
            corner_radius=theme.RADIUS_SM,
            cursor="hand2",
        )
        self.opt_parallel.set(self.parallel_choice)
        self.opt_parallel.pack(side="right")

    # =========================================================================
    #  STATE & INTERACTION HANDLERS
    # =========================================================================
    def _set_mode(self, mode: str) -> None:
        if self.mode == mode:
            return
        self.mode = mode
        self.btn_mode_presets.configure(
            fg_color=theme.BRAND_BLUE if mode == "presets" else "transparent",
            text_color=theme.TEXT_PRIMARY if mode == "presets" else theme.TEXT_SECONDARY,
        )
        self.btn_mode_target.configure(
            fg_color=theme.BRAND_BLUE if mode == "target" else "transparent",
            text_color=theme.TEXT_PRIMARY if mode == "target" else theme.TEXT_SECONDARY,
        )
        self._render_contextual_well()

    def _select_preset(self, key: str) -> None:
        self.preset_key = key
        self._render_contextual_well()

    def _set_target_unit(self, unit: str) -> None:
        self.target_unit = unit
        self.btn_unit_kb.configure(
            fg_color=theme.BRAND_BLUE if unit == "KB" else "transparent",
            text_color=theme.TEXT_PRIMARY if unit == "KB" else theme.TEXT_MUTED,
        )
        self.btn_unit_mb.configure(
            fg_color=theme.BRAND_BLUE if unit == "MB" else "transparent",
            text_color=theme.TEXT_PRIMARY if unit == "MB" else theme.TEXT_MUTED,
        )

    def _apply_target_shortcut(self, val: float, unit: str) -> None:
        self.target_val = val
        self.entry_target.delete(0, "end")
        self.entry_target.insert(0, str(int(val) if val == int(val) else val))
        self._set_target_unit(unit)

    def _toggle_advanced(self) -> None:
        self.advanced_expanded = not self.advanced_expanded
        if self.advanced_expanded:
            self.adv_drawer.pack(fill="x", padx=10, pady=(0, 8), after=self.adv_toggle_btn)
            self.adv_toggle_btn.configure(text="▾  Advanced Tuning (CRF, DPI, Hardware)")
        else:
            self.adv_drawer.pack_forget()
            self.adv_toggle_btn.configure(text="▸  Advanced Tuning (CRF, DPI, Hardware)")

    def update_output_path(self, path: str) -> None:
        self.output_dir = path
        self.lbl_output_path.configure(text=self._short_path(path))

    def set_running_state(self, is_running: bool) -> None:
        """Enable or disable buttons according to execution state."""
        self.btn_compress_all.configure(
            state="disabled" if is_running else "normal",
            text="Compressing..." if is_running else "Compress All",
        )
        self.btn_stop.configure(state="normal" if is_running else "disabled")

    def get_resolved_preset(self) -> str | Preset:
        """Return preset string or custom Preset object if advanced sliders were customized."""
        if self.advanced_expanded:
            return make_custom_preset(
                image_quality=int(self.s_quality.get()),
                image_max_dim=1920,
                video_crf=int(self.s_crf.get()),
                video_max_height=1080,
                audio_bitrate=int(self.s_abitrate.get()),
            )
        return self.preset_key

    def get_target_mb(self) -> float | None:
        """Return target size in MB if target mode is active, else None."""
        if self.mode != "target":
            return None
        try:
            val = float(self.entry_target.get().strip())
            if val <= 0:
                return None
            return val / 1024.0 if self.target_unit == "KB" else val
        except (ValueError, TypeError):
            return None

    def get_worker_count(self) -> int:
        """How many workers to spawn."""
        c = self.opt_parallel.get()
        if c == "Auto":
            cores = os.cpu_count() or 2
            return max(1, min(4, cores - 1))
        try:
            return max(1, int(c))
        except ValueError:
            return 1

    def _build_section_header(self, text: str) -> None:
        ctk.CTkLabel(
            self,
            text=text.upper(),
            font=theme.FONT_BADGE,
            text_color=theme.TEXT_MUTED,
            anchor="w",
        ).pack(fill="x", padx=10, pady=(8, 3))

    @staticmethod
    def _short_path(path: str, maxlen: int = 32) -> str:
        return path if len(path) <= maxlen else "…" + path[-maxlen:]

    def _handle_add_files(self) -> None:
        if self._on_add_files:
            self._on_add_files()

    def _handle_add_folder(self) -> None:
        if self._on_add_folder:
            self._on_add_folder()

    def _handle_change_output(self) -> None:
        if self._on_change_output:
            self._on_change_output()

    def _handle_open_output(self) -> None:
        if self._on_open_output:
            self._on_open_output()

    def _handle_start_compression(self) -> None:
        if self._on_start_compression:
            self._on_start_compression()

    def _handle_stop_compression(self) -> None:
        if self._on_stop_compression:
            self._on_stop_compression()
