"""
app.py — Main application shell for Tukdify MultiCompressor.
Hosts HeaderBar, StudioPanel, and Interactive Canvas (HeroDropzone vs Queue).
Preserves 100% of engine compression and cancellation functionality.
"""

from __future__ import annotations

import ctypes
import os
import queue
import sys
import threading
import time
import tkinter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk
from PIL import Image

try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
    _DND_OK = True
except Exception:
    _DND_OK = False

from compressor import config, history, __version__, __app_name__
from compressor.engine import compress_path, detect_kind, estimate_reduction
from compressor.presets import DEFAULT_PRESET, PRESETS, Preset
from compressor.utils import file_size, human_size, open_in_file_manager

from . import theme
from .header import HeaderBar
from .dropzone import HeroDropzone
from .studio import StudioPanel
from .dialogs import (
    HistoryDialog,
    SettingsDialog,
    SupportDialog,
    FollowDialog,
    AboutDialog,
)


class CompressorApp(ctk.CTk):
    """Main desktop application window following Concept D — Hybrid Studio."""

    def __init__(self, initial_files: list[str] | None = None):
        super().__init__()

        # Register Windows AppUserModelID for taskbar pinning and grouping
        if sys.platform.startswith("win"):
            try:
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Tukdify.MultiCompressor")
            except Exception:
                pass

        # Load saved settings
        self.settings = config.load_settings()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # Enable native Drag & Drop if available
        if _DND_OK:
            try:
                self.TkdndVersion = TkinterDnD._require(self)
            except Exception:
                pass

        self.title(f"{__app_name__} — Universal Media Optimizer")
        self.geometry("1040x720")
        self.minsize(880, 640)
        self.configure(fg_color=theme.BG_OBSIDIAN)

        # Set taskbar / window icon
        ico_p = theme.app_icon_path()
        if ico_p and ico_p.exists():
            try:
                if sys.platform.startswith("win"):
                    self.iconbitmap(str(ico_p))
                else:
                    self._icon_img = tkinter.PhotoImage(file=str(ico_p))
                    self.iconphoto(True, self._icon_img)
            except Exception:
                pass

        # State
        self.files: list[str] = []
        self.output_dir: str = self.settings.get("output_dir", str(Path.home() / "Downloads" / "Compressed"))
        self.is_running = False
        self.cancel_event = threading.Event()
        self.row_widgets: dict[str, dict] = {}
        self._batch_start_time: float = 0.0
        self._ui_queue: queue.Queue = queue.Queue()

        self._build_ui()
        self._register_dnd()
        self._poll_ui_queue()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        # Preload initial files from CLI / Explorer context menu
        if initial_files:
            for p in initial_files:
                self._add_path_to_queue(p)
            self._update_canvas_state()

    # =========================================================================
    #  UI CONSTRUCTION (Header + 2-Column Split)
    # =========================================================================
    def _build_ui(self) -> None:
        # ---- 1. Top Global Navigation Header ----
        self.header = HeaderBar(
            self,
            on_history_click=lambda: HistoryDialog(self),
            on_settings_click=lambda: SettingsDialog(self, on_saved=self._on_settings_saved),
            on_follow_click=lambda: FollowDialog(self),
            on_support_click=lambda: SupportDialog(self),
            on_about_click=lambda: AboutDialog(self),
        )
        self.header.pack(fill="x", side="top")

        # ---- 2. Main Body Split Container ----
        self.body_container = ctk.CTkFrame(self, fg_color=theme.BG_OBSIDIAN)
        self.body_container.pack(fill="both", expand=True)

        # Left Column: Studio Panel
        self.studio = StudioPanel(
            self.body_container,
            on_add_files=self._choose_files,
            on_add_folder=self._choose_folder,
            on_change_output=self._choose_output_dir,
            on_open_output=lambda: open_in_file_manager(self.output_dir),
            on_start_compression=self._start_batch_compression,
            on_stop_compression=self._stop_batch_compression,
            initial_output_dir=self.output_dir,
            initial_preset=self.settings.get("preset", DEFAULT_PRESET),
            initial_mode=self.settings.get("mode", "presets"),
            initial_target_val=self.settings.get("target_val", 25),
            initial_target_unit=self.settings.get("target_unit", "MB"),
            initial_parallel=self.settings.get("parallel", "Auto"),
        )
        self.studio.pack(side="left", fill="y", padx=(0, 1))

        # Right Column: Interactive Canvas
        self.canvas_container = ctk.CTkFrame(self.body_container, fg_color=theme.BG_OBSIDIAN)
        self.canvas_container.pack(side="right", fill="both", expand=True, padx=14, pady=14)

        # Hero Dropzone (Shown when queue is empty)
        self.hero_dropzone = HeroDropzone(
            self.canvas_container,
            on_add_files=self._choose_files,
            on_add_folder=self._choose_folder,
        )

        # Queue View Frame (Shown when files are queued)
        self.queue_frame = ctk.CTkFrame(self.canvas_container, fg_color="transparent")

        # Queue Header & Actions
        q_header = ctk.CTkFrame(self.queue_frame, fg_color="transparent")
        q_header.pack(fill="x", pady=(0, 8))

        self.lbl_queue_count = ctk.CTkLabel(
            q_header,
            text="QUEUED MEDIA (0 files)",
            font=theme.FONT_HEADER,
            text_color=theme.TEXT_PRIMARY,
        )
        self.lbl_queue_count.pack(side="left")

        btn_box = ctk.CTkFrame(q_header, fg_color="transparent")
        btn_box.pack(side="right")

        self.btn_clear_completed = ctk.CTkButton(
            btn_box,
            text="Clear Done",
            width=80,
            height=26,
            fg_color=theme.SURFACE_CARD,
            hover_color=theme.SURFACE_HOVER,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            font=theme.FONT_BADGE,
            text_color=theme.TEXT_SECONDARY,
            corner_radius=theme.RADIUS_SM,
            cursor="hand2",
            command=self._clear_completed,
        )
        self.btn_clear_completed.pack(side="left", padx=(0, 4))

        self.btn_clear_all = ctk.CTkButton(
            btn_box,
            text="Clear All",
            width=76,
            height=26,
            fg_color=theme.SURFACE_CARD,
            hover_color=theme.STATUS_ERROR_BG,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            font=theme.FONT_BADGE,
            text_color=theme.TEXT_SECONDARY,
            corner_radius=theme.RADIUS_SM,
            cursor="hand2",
            command=self._clear_queue,
        )
        self.btn_clear_all.pack(side="left")

        # Scrollable Cards List
        self.queue_list = ctk.CTkScrollableFrame(
            self.queue_frame,
            fg_color=theme.SURFACE_STUDIO,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            corner_radius=theme.RADIUS_MD,
        )
        self.queue_list.pack(fill="both", expand=True, pady=(0, 10))

        # Batch Summary Bottom Dock
        self.summary_dock = ctk.CTkFrame(
            self.queue_frame,
            fg_color=theme.SURFACE_CARD,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            corner_radius=theme.RADIUS_MD,
            height=50,
        )
        self.summary_dock.pack(fill="x")
        self.summary_dock.pack_propagate(False)

        self.lbl_batch_summary = ctk.CTkLabel(
            self.summary_dock,
            text="Ready to compress.",
            font=theme.FONT_BODY,
            text_color=theme.TEXT_SECONDARY,
        )
        self.lbl_batch_summary.pack(side="left", padx=14)

        self.btn_open_out_dock = ctk.CTkButton(
            self.summary_dock,
            text="Open Folder ↗",
            width=106,
            height=30,
            fg_color=theme.SURFACE_ELEVATED,
            hover_color=theme.SURFACE_HOVER,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            font=theme.FONT_CAPTION_BOLD,
            text_color=theme.BRAND_CYAN,
            corner_radius=theme.RADIUS_SM,
            cursor="hand2",
            command=lambda: open_in_file_manager(self.output_dir),
        )
        self.btn_open_out_dock.pack(side="right", padx=10)

        # Initial canvas state
        self._update_canvas_state()

    # =========================================================================
    #  CANVAS & QUEUE STATE MANAGEMENT
    # =========================================================================
    def _update_canvas_state(self) -> None:
        if len(self.files) == 0:
            self.queue_frame.pack_forget()
            self.hero_dropzone.pack(fill="both", expand=True)
        else:
            self.hero_dropzone.pack_forget()
            self.queue_frame.pack(fill="both", expand=True)
            self._refresh_queue_header()

    def _refresh_queue_header(self) -> None:
        n = len(self.files)
        total_b = sum(file_size(f) for f in self.files)
        self.lbl_queue_count.configure(
            text=f"ACTIVE QUEUE — {n} file{'s' if n != 1 else ''} ({human_size(total_b)})"
        )

    def _add_path_to_queue(self, path: str) -> None:
        if not path or not os.path.exists(path) or path in self.files:
            return
        self.files.append(path)
        self._build_card_row(path)

    def _build_card_row(self, path: str) -> None:
        kind = detect_kind(path)
        badge_spec = theme.format_badge_spec(kind)
        sz = human_size(file_size(path))
        stem = Path(path).name

        card = ctk.CTkFrame(
            self.queue_list,
            fg_color=theme.SURFACE_CARD,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            corner_radius=theme.RADIUS_MD,
            height=56,
        )
        card.pack(fill="x", padx=4, pady=2)
        card.pack_propagate(False)

        # Left Badge
        b_frame = ctk.CTkFrame(
            card,
            fg_color=badge_spec["bg"],
            border_width=1,
            border_color=badge_spec["color"],
            corner_radius=theme.RADIUS_SM,
        )
        b_frame.pack(side="left", padx=8, pady=8)
        ctk.CTkLabel(
            b_frame,
            text=badge_spec["label"],
            font=theme.FONT_BADGE,
            text_color=badge_spec["color"],
            padx=5,
            pady=2,
        ).pack()

        # Center Metadata & Progress
        center_f = ctk.CTkFrame(card, fg_color="transparent")
        center_f.pack(side="left", fill="both", expand=True, padx=4, pady=6)

        top_line = ctk.CTkFrame(center_f, fg_color="transparent")
        top_line.pack(fill="x")

        lbl_name = ctk.CTkLabel(
            top_line,
            text=self._short_stem(stem),
            font=theme.FONT_BODY_BOLD,
            text_color=theme.TEXT_PRIMARY,
            anchor="w",
        )
        lbl_name.pack(side="left")

        lbl_size = ctk.CTkLabel(
            top_line,
            text=f"  •  {sz}",
            font=theme.FONT_CAPTION,
            text_color=theme.TEXT_MUTED,
        )
        lbl_size.pack(side="left")

        # Reduction estimate hint
        est = estimate_reduction(path)
        lbl_est = ctk.CTkLabel(
            top_line,
            text=f" ({est})",
            font=theme.FONT_CAPTION_BOLD,
            text_color=theme.BRAND_CYAN,
        )
        lbl_est.pack(side="left")

        # Progress bar
        pbar = ctk.CTkProgressBar(
            center_f,
            height=5,
            fg_color=theme.SURFACE_STUDIO,
            progress_color=theme.BRAND_BLUE,
        )
        pbar.set(0.0)
        pbar.pack(fill="x", pady=(3, 0))

        # Right Action & Result Status
        right_f = ctk.CTkFrame(card, fg_color="transparent")
        right_f.pack(side="right", padx=8, pady=6)

        lbl_res = ctk.CTkLabel(
            right_f,
            text="Queued",
            font=theme.FONT_CAPTION_BOLD,
            text_color=theme.TEXT_MUTED,
            width=84,
            anchor="e",
        )
        lbl_res.pack(side="left", padx=(0, 6))

        btn_del = ctk.CTkButton(
            right_f,
            text="✕",
            width=24,
            height=24,
            fg_color="transparent",
            hover_color=theme.STATUS_ERROR_BG,
            font=theme.FONT_BODY_BOLD,
            text_color=theme.TEXT_MUTED,
            corner_radius=theme.RADIUS_SM,
            cursor="hand2",
            command=lambda p=path: self._remove_one_file(p),
        )
        btn_del.pack(side="left")

        self.row_widgets[path] = {
            "card": card,
            "bar": pbar,
            "result": lbl_res,
            "right_f": right_f,
            "btn_del": btn_del,
            "preview_added": False,
            "status": "queued",
        }

    def _remove_one_file(self, path: str) -> None:
        if self.is_running or path not in self.files:
            return
        self.files.remove(path)
        w = self.row_widgets.pop(path, None)
        if w and "card" in w:
            w["card"].destroy()
        self._update_canvas_state()

    def _clear_queue(self) -> None:
        if self.is_running:
            return
        self.files.clear()
        for w in self.row_widgets.values():
            w["card"].destroy()
        self.row_widgets.clear()
        self._update_canvas_state()

    def _clear_completed(self) -> None:
        """Remove completed or failed items, keeping remaining uncompressed files."""
        if self.is_running:
            return
        to_remove = [p for p, w in self.row_widgets.items() if w.get("status") in ("completed", "failed", "cancelled")]
        for p in to_remove:
            self._remove_one_file(p)

    # =========================================================================
    #  COMPRESSION EXECUTION & THREADING (100% Engine Safety)
    # =========================================================================
    def _start_batch_compression(self) -> None:
        if self.is_running or not self.files:
            return

        self.is_running = True
        self.cancel_event.clear()
        self._batch_start_time = time.perf_counter()
        self.studio.set_running_state(True)
        self.btn_clear_all.configure(state="disabled")
        self.btn_clear_completed.configure(state="disabled")

        preset = self.studio.get_resolved_preset()
        target_mb = self.studio.get_target_mb()

        # Reset all row status labels & progress bars
        for path, w in self.row_widgets.items():
            w["bar"].configure(progress_color=theme.BRAND_BLUE)
            w["bar"].set(0.0)
            w["result"].configure(text="Preparing...", text_color=theme.BRAND_CYAN)
            w["btn_del"].configure(state="disabled")
            w["status"] = "compressing"

        self.lbl_batch_summary.configure(
            text=f"Compressing {len(self.files)} file(s)...",
            text_color=theme.TEXT_PRIMARY,
        )

        threading.Thread(
            target=self._run_batch,
            args=(preset, target_mb),
            daemon=True,
        ).start()

    def _stop_batch_compression(self) -> None:
        if not self.is_running:
            return
        self.cancel_event.set()
        self.lbl_batch_summary.configure(
            text="Stopping... Cancelling active tasks.",
            text_color=theme.STATUS_WARNING,
        )

    def _compress_one(self, path: str, preset: str | Preset, target_mb: float | None) -> dict:
        def cb(pct: float) -> None:
            self._ui(lambda: self.row_widgets[path]["bar"].set(pct / 100.0))

        self._ui(lambda: self.row_widgets[path]["result"].configure(text="Compressing...", text_color=theme.BRAND_CYAN))

        result = compress_path(
            path,
            self.output_dir,
            preset,
            cb,
            self.cancel_event,
            target_mb=target_mb,
        )
        self._update_row_result(path, result)
        return result

    def _update_row_result(self, path: str, result: dict) -> None:
        if path not in self.row_widgets:
            return

        w = self.row_widgets[path]

        if result.get("cancelled"):
            w["status"] = "cancelled"
            self._ui(lambda: w["result"].configure(text="Cancelled", text_color=theme.STATUS_WARNING))
            self._ui(lambda: w["bar"].configure(progress_color=theme.STATUS_WARNING))
            return

        # Note: History record is authoritatively written by engine.compress_path().
        # No duplicate write here to ensure exactly one record per compression run.

        if result.get("success"):
            w["status"] = "completed"
            saved_pct = result.get("saved_percent", 0)
            note = result.get("note", "")
            if note and saved_pct <= 0.5:
                txt = f"✓ {note}"[:18]
            else:
                txt = f"✓ −{saved_pct}%"
            self._ui(lambda: w["result"].configure(text=txt, text_color=theme.STATUS_SUCCESS))
            self._ui(lambda: w["bar"].configure(progress_color=theme.STATUS_SUCCESS))
            self._ui(lambda: w["bar"].set(1.0))
            self._ui(lambda: self._add_preview_button(path, result))
        else:
            w["status"] = "failed"
            reason = result.get("error", "Failed")
            self._ui(lambda: w["result"].configure(text=f"✗ {reason}"[:18], text_color=theme.STATUS_ERROR))
            self._ui(lambda: w["bar"].configure(progress_color=theme.STATUS_ERROR))
            self._ui(lambda: w["bar"].set(1.0))

    def _add_preview_button(self, path: str, result: dict) -> None:
        if detect_kind(path) != "image":
            return
        w = self.row_widgets.get(path)
        if not w or w.get("preview_added"):
            return
        w["preview_added"] = True
        out_path = result.get("output", "")

        btn_compare = ctk.CTkButton(
            w["right_f"],
            text="👁 Compare",
            width=76,
            height=24,
            fg_color=theme.SURFACE_ELEVATED,
            hover_color=theme.SURFACE_HOVER,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            font=theme.FONT_BADGE,
            text_color=theme.BRAND_CYAN,
            corner_radius=theme.RADIUS_SM,
            cursor="hand2",
            command=lambda: self._show_image_compare(path, out_path),
        )
        btn_compare.pack(side="left", padx=(0, 4), before=w["btn_del"])

    def _show_image_compare(self, original: str, compressed: str) -> None:
        win = ctk.CTkToplevel(self)
        win.title("Before / After Quality Inspector")
        win.geometry("820x520")
        win.minsize(680, 440)
        win.configure(fg_color=theme.BG_OBSIDIAN)
        win.transient(self)
        win.after(100, lambda: (win.lift(), win.focus_set(), win.grab_set()))
        win.bind("<Escape>", lambda e: (win.grab_release(), win.destroy()))
        win._imgs = []

        header = ctk.CTkFrame(win, fg_color=theme.SURFACE_STUDIO, height=44, corner_radius=0)
        header.pack(fill="x")
        ctk.CTkLabel(
            header,
            text="IMAGE QUALITY INSPECTION",
            font=theme.FONT_BADGE,
            text_color=theme.TEXT_PRIMARY,
        ).pack(side="left", padx=16)

        def close_modal():
            try:
                win.grab_release()
            except Exception:
                pass
            win.destroy()

        ctk.CTkButton(
            header,
            text="Close (Esc)",
            width=80,
            height=26,
            fg_color=theme.SURFACE_CARD,
            hover_color=theme.SURFACE_HOVER,
            font=theme.FONT_BADGE,
            cursor="hand2",
            command=close_modal,
        ).pack(side="right", padx=12, pady=8)

        body = ctk.CTkFrame(win, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=16, pady=16)

        def make_panel(parent, label: str, img_path: str, side: str):
            f = ctk.CTkFrame(
                parent,
                fg_color=theme.SURFACE_CARD,
                border_width=1,
                border_color=theme.BORDER_SUBTLE,
                corner_radius=theme.RADIUS_MD,
            )
            f.pack(side=side, fill="both", expand=True, padx=8)

            try:
                im = Image.open(img_path)
                im.thumbnail((360, 360), Image.LANCZOS)
                cimg = ctk.CTkImage(light_image=im, dark_image=im, size=im.size)
                win._imgs.append(cimg)
                ctk.CTkLabel(f, image=cimg, text="").pack(pady=12, expand=True)
            except Exception:
                ctk.CTkLabel(f, text="(Preview unavailable)", font=theme.FONT_BODY, text_color=theme.TEXT_MUTED).pack(pady=60)

            sz = human_size(file_size(img_path)) if os.path.exists(img_path) else "—"
            ctk.CTkLabel(f, text=f"{label}: {sz}", font=theme.FONT_BODY_BOLD, text_color=theme.TEXT_PRIMARY).pack(pady=(0, 12))

        make_panel(body, "Original Source", original, "left")
        make_panel(body, "Compressed Output", compressed, "right")

    def _run_batch(self, preset: str | Preset, target_mb: float | None) -> None:
        total_before = total_after = 0
        ok = 0
        failed = 0
        workers = self.studio.get_worker_count()

        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = {
                pool.submit(self._compress_one, p, preset, target_mb): p
                for p in list(self.files)
            }
            for fut in as_completed(futures):
                result = fut.result()
                if result.get("cancelled"):
                    continue
                total_before += result.get("original_bytes", 0)
                total_after += result.get("compressed_bytes", 0)
                if result.get("success"):
                    ok += 1
                else:
                    failed += 1

        elapsed = time.perf_counter() - self._batch_start_time
        saved = total_before - total_after
        pct = (saved / total_before * 100) if total_before else 0
        cancelled = self.cancel_event.is_set()

        if cancelled:
            status_txt = f"Stopped · {ok}/{len(self.files)} completed · Saved {human_size(saved)} · {elapsed:.1f}s"
            status_color = theme.STATUS_WARNING
        elif failed > 0 and ok == 0:
            status_txt = f"Batch Failed · 0/{len(self.files)} succeeded · {elapsed:.1f}s"
            status_color = theme.STATUS_ERROR
        else:
            status_txt = f"Batch Done · {ok}/{len(self.files)} files · Saved {human_size(saved)} (−{pct:.1f}%) · {elapsed:.1f}s"
            status_color = theme.STATUS_SUCCESS

        self._ui(lambda: self.lbl_batch_summary.configure(
            text=status_txt,
            text_color=status_color,
        ))
        self._ui(self._finish_batch)

    def _finish_batch(self) -> None:
        self.is_running = False
        self.studio.set_running_state(False)
        self.btn_clear_all.configure(state="normal")
        self.btn_clear_completed.configure(state="normal")
        for w in self.row_widgets.values():
            w["btn_del"].configure(state="normal")

    def _on_settings_saved(self, new_settings: dict) -> None:
        """Callback when user saves settings from the Settings dialog."""
        self.settings.update(new_settings)
        if "output_dir" in new_settings:
            self.output_dir = new_settings["output_dir"]
            self.studio.update_output_path(self.output_dir)
        if "preset" in new_settings:
            self.studio.preset_key = new_settings["preset"]
            self.studio._render_contextual_well()
        if "parallel" in new_settings:
            self.studio.opt_parallel.set(new_settings["parallel"])
        if "target_unit" in new_settings:
            self.studio._set_target_unit(new_settings["target_unit"])

    # =========================================================================
    #  DRAG AND DROP & FILE PICKERS
    # =========================================================================
    def _register_dnd(self) -> None:
        if not _DND_OK:
            return
        try:
            self.drop_target_register(DND_FILES)
            self.dnd_bind("<<Drop>>", self._on_dnd_drop)
            self.dnd_bind("<<DragEnter>>", lambda e: self.hero_dropzone.set_hover_highlight(True))
            self.dnd_bind("<<DragLeave>>", lambda e: self.hero_dropzone.set_hover_highlight(False))
        except Exception:
            pass

    def _on_dnd_drop(self, event) -> None:
        self.hero_dropzone.set_hover_highlight(False)
        raw_data = event.data
        if not raw_data:
            return

        paths: list[str] = []
        if "{" in raw_data:
            import re
            paths = re.findall(r"\{([^}]+)\}", raw_data)
        else:
            paths = raw_data.split()

        for p in paths:
            clean_p = p.strip('"').strip("'")
            if os.path.exists(clean_p):
                self._add_path_to_queue(clean_p)
        self._update_canvas_state()

    def _choose_files(self) -> None:
        chosen = filedialog.askopenfilenames(
            title="Select Media Files to Compress",
            filetypes=[
                ("All Supported Files", "*.mp4 *.mov *.mkv *.avi *.webm *.jpg *.jpeg *.png *.webp *.heic *.bmp *.mp3 *.wav *.aac *.flac *.m4a *.pdf *.7z *.zip"),
                ("Videos", "*.mp4 *.mov *.mkv *.avi *.webm"),
                ("Images", "*.jpg *.jpeg *.png *.webp *.heic *.bmp"),
                ("Audio", "*.mp3 *.wav *.aac *.flac *.m4a"),
                ("PDF Documents", "*.pdf"),
                ("All Files", "*.*"),
            ],
        )
        if chosen:
            for p in chosen:
                self._add_path_to_queue(p)
            self._update_canvas_state()

    def _choose_folder(self) -> None:
        folder = filedialog.askdirectory(title="Select Folder to Compress into .7z")
        if folder:
            self._add_path_to_queue(folder)
            self._update_canvas_state()

    def _choose_output_dir(self) -> None:
        d = filedialog.askdirectory(
            title="Choose Compressed Output Directory",
            initialdir=self.output_dir,
        )
        if d:
            self.output_dir = d
            self.studio.update_output_path(d)

    # =========================================================================
    #  HELPERS & LIFECYCLE
    # =========================================================================
    def _poll_ui_queue(self) -> None:
        """Drain thread-safe UI updates on the main Tk event loop."""
        try:
            while True:
                fn = self._ui_queue.get_nowait()
                try:
                    fn()
                except Exception:
                    pass
        except queue.Empty:
            pass
        try:
            self.after(20, self._poll_ui_queue)
        except Exception:
            pass

    def _ui(self, fn) -> None:
        self._ui_queue.put(fn)

    def _on_close(self) -> None:
        self.settings.update({
            "preset": self.studio.preset_key,
            "output_dir": self.output_dir,
            "mode": self.studio.mode,
            "target_val": self.studio.target_val,
            "target_unit": self.studio.target_unit,
            "parallel": self.studio.parallel_choice,
        })
        config.save_settings(self.settings)
        self.destroy()

    @staticmethod
    def _short_stem(name: str, maxlen: int = 36) -> str:
        return name if len(name) <= maxlen else name[:maxlen - 3] + "…"


def run(initial_files: list[str] | None = None) -> None:
    CompressorApp(initial_files=initial_files).mainloop()
