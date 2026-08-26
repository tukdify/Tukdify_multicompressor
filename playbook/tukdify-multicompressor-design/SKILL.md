---
name: tukdify-multicompressor-design
description: Authoritative, comprehensive design system, visual token specification, and desktop UX architecture for Tukdify MultiCompressor. Enforces Tukdify brand identity, Metal Silver Falcon branding, two-column Studio/Canvas layout, target-size compression workflows, progressive disclosure, and Windows packaging standards.
---

# Tukdify MultiCompressor Desktop Design Skill

This skill defines the complete product design system, user-experience architecture, interaction rules, and visual tokens for **Tukdify MultiCompressor** — the universal, offline-first media optimization tool in the **Tukdify Creator Ecosystem**.

---

## 1. Product Identity & Ecosystem Architecture

### Brand Hierarchy
```
┌─────────────────────────────────────────────────────────────┐
│ UMBRELLA BRAND: Tukdify                                     │
│ Publisher: Tukdify  •  Ecosystem: Tukdify Creator Suite     │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│   DESKTOP APPLICATIONS:                                     │
│   • Tukdify Clips — AI Long-Form to Viral Shorts Studio     │
│   • Tukdify Video Downloader — 4K & MP3 Ingestion Utility   │
│   • Tukdify MultiCompressor — Universal Media Optimizer     │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

- **Product Name:** `Tukdify MultiCompressor`
- **Application Byline:** `Universal Media Optimizer for Creators & Editors`
- **Executable Binary:** `Tukdify-MultiCompressor.exe`
- **Installer Binary:** `Tukdify-MultiCompressor-Setup-1.0.0.exe`
- **Windows AppUserModelID:** `Tukdify.MultiCompressor`
- **Brand Icon:** Canonical Metal Silver Falcon with Cyan eye (`assets/tukdify.ico`).

---

## 2. Design Token Architecture (`ui/theme.py`)

All visual styling must inherit strictly from centralized semantic tokens.

```python
# Semantic Design Tokens Specification
THEME_TOKENS = {
    # Surfaces & Depth Hierarchy
    "bg_obsidian":      "#0A0D14",  # Main window root canvas
    "surface_studio":   "#0E131F",  # Studio control panel (left)
    "surface_card":     "#141A29",  # Active cards, input wells, queue rows
    "surface_elevated": "#1A2236",  # Modals, dialogs, tooltip popups

    # Structural Borders
    "border_subtle":    "#1E293B",  # Inactive card borders (1px)
    "border_hover":     "#334155",  # Hovered border state
    "border_active":    "#2563EB",  # Focused / selected state ring

    # Typography & Text
    "text_primary":     "#F8FAFC",  # Headers, active titles, high-contrast values
    "text_secondary":   "#94A3B8",  # Secondary labels, description text
    "text_muted":       "#64748B",  # Placeholders, format badges, hints
    "text_disabled":    "#475569",  # Disabled controls

    # Brand Colors & Accents
    "brand_blue":       "#2563EB",  # Primary CTA, active pill highlight
    "brand_blue_hover": "#3B82F6",  # CTA hover
    "brand_blue_active":"#1D4ED8",  # CTA pressed
    "brand_cyan":       "#06B6D4",  # Technical metrics, reduction badges
    "brand_cyan_hover": "#22D3EE",  # Cyan hover

    # Status Colors
    "status_success":   "#10B981",  # Emerald green (completed, % saved)
    "status_warning":   "#F59E0B",  # Amber (warning, file already optimal)
    "status_error":     "#EF4444",  # Rose red (failure, disk full, locked)
    "status_info":      "#3B82F6",  # Working / running indicator

    # Geometry & Radii
    "radius_sm":        6,          # Badges, unit pills, small buttons
    "radius_md":        10,         # Preset pills, inputs, queue cards
    "radius_lg":        14,         # Main studio container, dropzone canvas

    # Typography Scale (Segoe UI / SF Pro / Sans-Serif)
    "font_title":       ("Segoe UI", 17, "bold"),
    "font_header":      ("Segoe UI", 13, "bold"),
    "font_body":        ("Segoe UI", 12, "normal"),
    "font_caption":     ("Segoe UI", 11, "normal"),
    "font_badge":       ("Segoe UI", 10, "bold"),
    "font_mono":        ("Consolas", 11, "normal"),
}
```

---

## 3. Desktop UX & Layout Architecture

### Two-Column Studio / Canvas Paradigm
```
┌─────────────────────────────────────────────────────────────────────────────┐
│ 🦅  Tukdify MultiCompressor  v1.0.0       [Compress] [History] [Support] [⚙]│
├──────────────────────────────────────┬──────────────────────────────────────┤
│                                      │                                      │
│   LEFT PANEL: STUDIO CONTROLS        │   RIGHT PANEL: CANVAS & QUEUE        │
│   (Fixed Width: 380–420px)           │   (Flexible Stretch = 1)             │
│                                      │                                      │
│  ┌────────────────────────────────┐  │  ┌────────────────────────────────┐  │
│  │ 1. INGESTION                   │  │  │ HERO DROPZONE (When Empty)     │  │
│  │ [ 📁 Browse Files ] [ Folders ]│  │  │   2px dashed #334155 border    │  │
│  └────────────────────────────────┘  │  │   "Drag & drop files or folders│  │
│  ┌────────────────────────────────┐  │  │    to compress instantly"      │  │
│  │ 2. MODE SELECTOR               │  │  └────────────────────────────────┘  │
│  │ [• Quick Presets] [Target Size]│  │                                      │
│  └────────────────────────────────┘  │  ┌────────────────────────────────┐  │
│  ┌────────────────────────────────┐  │  │ ACTIVE QUEUE CARDS (When Loaded│  │
│  │ 3. PRESET PILLS / TARGET WELL  │  │  │  [🎬 video1.mp4 748MB -> 94MB] │  │
│  │ [High] [Balanced] [Small] ...  │  │  │   [████████████████] 100% ✓    │  │
│  │ OR: [ 50 ] [ KB ▾ ] [Govt Post]│  │  │  [📄 scan.pdf  12MB -> 480KB]  │  │
│  └────────────────────────────────┘  │  │   [██████████░░░░░░] 64% ⏳    │  │
│  ┌────────────────────────────────┐  │  │  [🖼️ photo.heic 8.2MB -> 1MB]  │  │
│  │ 4. OUTPUT DIRECTORY            │  │  │   [ queued ] 👁 Preview        │  │
│  │ C:/Users/.../Compressed [Change│  │  └────────────────────────────────┘  │
│  └────────────────────────────────┘  │                                      │
│  ┌────────────────────────────────┐  │  ┌────────────────────────────────┐  │
│  │ ▸ Advanced Tuning (CRF, DPI)   │  │  │ BATCH SUMMARY & ACTIONS        │  │
│  └────────────────────────────────┘  │  │ 3 files · Saved 672 MB (−88%)  │  │
│                                      │  │ [ 📁 Open Folder ] [ 🗑 Clear ] │  │
│  ┌────────────────────────────────┐  │  └────────────────────────────────┘  │
│  │ 🚀  COMPRESS ALL  (52px CTA)   │  │                                      │
│  │ [ ⏹ Stop Execution ]           │  │                                      │
│  └────────────────────────────────┘  │                                      │
└──────────────────────────────────────┴──────────────────────────────────────┘
```

### Laptop Floor & Responsiveness
- **Baseline Floor:** `1366 × 768` (budget creator laptop with 100% or 125% scaling).
- **Default Launch Bounds:** `1040 × 720` px.
- **Minimum Window Floor:** `880 × 640` px (`minsize(880, 640)`).
- Left studio panel is wrapped in a vertical scrollable container so no control is clipped even on low-resolution displays.

---

## 4. Compression Workflows & Interaction Design

### A. Preset Workflow (Default)
1. **Ingest:** User drags media files or clicks "Browse Files".
2. **Select Preset:** User clicks a segmented pill (`High Quality`, `Balanced`, `Small Size`, `Social / 1080p`, `Email / Tiny`).
3. **Execute:** User clicks dominant 52px `🚀 Compress All` button.
4. **Inspect:** Real-time progress bars update; upon completion, user clicks "Open Folder" or compares images via before/after inspector `[ 👁 ]`.

### B. Target-Size Workflow (First-Class Feature)
1. User switches mode pill to **Target Size**.
2. Studio reveals a dedicated target well:
   - Numeric input field (e.g. `25` or `50`).
   - Unit toggle pill (`MB` or `KB`).
   - Quick shortcut pills: `[ 50 KB (Govt Form) ]` `[ 25 MB (Email) ]` `[ 8 MB (Discord) ]` `[ 500 KB (PDF) ]`.
3. Engine runs precision binary-search or bitrate solvers to compress exactly under the limit.

### C. Collapsible Advanced Drawer
- `▸ Advanced Tuning` accordion expands smoothly without jarring layout shifts.
- Provides fine-tuning controls:
  - Video CRF slider (18–35) with live quality label.
  - Video Max Height (360p–2160p).
  - Audio Bitrate (64–256 kbps).
  - Image Quality slider (10–100).
  - Parallel Workers selector (Auto, 1, 2, 3, 4).

---

## 5. Ecosystem & Dialog Standards

1. **Top Global Navigation:**
   - Left: Metal Silver Falcon mark + `Tukdify MultiCompressor` + version badge (`v1.0.0`).
   - Right: Navigation pills for `Compress`, `History`, `Support`, and `Follow`.
2. **Support Dialog:**
   - Offers UPI and Crypto (Binance Pay) with instant one-click copy buttons and "Copied!" feedback tooltips.
3. **Follow / Community Dialog:**
   - Direct links to GitHub repository, creator tools suite, and updates.
4. **Lifetime Stats Modal:**
   - Celebratory dashboard showing total files compressed, lifetime gigabytes saved, and average compression ratio.

---

## 6. Engine Invariant Guarantees

The visual redesign is strictly a presentation and interaction layer. The following verified engine invariants must remain **100% frozen and untouched**:
1. **Mathematical Solvers:** Video 2-pass bitrate math, Image binary-search quality solver, PDF PyMuPDF xref image downsampler, and py7zr archive streaming.
2. **Non-Destructive Output:** Always append `_compressed` suffix; never overwrite input files.
3. **Negative Growth Protection:** If output is larger than original, safely preserve the original.
4. **Cooperative Subprocess Cancellation:** Poll `cancel_event.is_set()` during FFmpeg streaming and delete partial temporary outputs cleanly.
5. **Thread Safety:** All worker thread callbacks must dispatch to the UI thread via `self.after(0, fn)`.
