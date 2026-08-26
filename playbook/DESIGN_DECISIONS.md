# Tukdify MultiCompressor — Design Decisions & Architectural Rationale

This document records the foundational design decisions, UX rationale, and architectural trade-offs established for **Tukdify MultiCompressor** (Concept D — Hybrid Studio).

---

## 1. Studio/Canvas Two-Column Architecture
* **Decision:** Adopt a fixed-width left Studio panel (390–420px) paired with an adaptive, flexible right Canvas (stretch=1), echoing the Tukdify Clips and Video Downloader layout paradigm.
* **Why:** Single-column vertical stacking creates chaotic scrolling and pushes queue feedback off-screen. A horizontal two-column split establishes a natural mental model: **Configuration on the Left $\rightarrow$ Ingestion & Execution Monitoring on the Right**.
* **Clips Parity vs Differentiation:** Shares the Studio/Canvas visual hierarchy while tailoring the left panel controls specifically to batch media optimization and exact target-size math.

---

## 2. Parity for Target-Size Mode
* **Decision:** Implement Compression Mode as a high-visibility segmented pill switch (`[• Quick Presets] [ Target Size (MB/KB) ]`), granting equal weight to target-size constraints and preset-based compression.
* **Why:** The ability to compress media to an exact byte threshold (e.g. `<50 KB` for government/exam portals, `<25 MB` for email, `<8 MB` for Discord) is MultiCompressor's killer competitive advantage. Hiding it in a checkbox or submenu buried the product's primary value.
* **Interaction:** Switching to *Target Size* smoothly transforms the preset selector into a dedicated numeric stepper, unit pill (`MB` / `KB`), and quick portal shortcut buttons (`50 KB Govt Form`, `25 MB Email`, `8 MB Discord`, `500 KB PDF`) without shifting the page layout.

---

## 3. Hero Dropzone Empty State
* **Decision:** Replace the barren empty table placeholder with an active, illustrated Hero Dropzone Canvas featuring format pills (`🎬 Video`, `🖼️ Image`, `🎵 Audio`, `📄 PDF`, `📦 Archives`), dual picker buttons (`Browse Files`, `Browse Folder`), and interactive cyan glow on drag-over.
* **Why:** First impressions dictate perceived quality. An inviting, active dropzone immediately communicates offline privacy, multi-format versatility, and tactile responsiveness.

---

## 4. Progressive Disclosure via Collapsible Tuning Drawer
* **Decision:** Encapsulate deep technical levers (CRF, resolution height caps, audio bitrates, PDF DPI, worker threads) inside a collapsible accordion drawer (`▸ Advanced Tuning`), defaulting to collapsed.
* **Why:** Over 85% of users only need a single preset (e.g. *Balanced*) or an exact target size. Exposing 10+ sliders on launch causes cognitive fatigue. Placing them in a clean drawer gives power users 100% control without overwhelming everyday creators.

---

## 5. Rich Per-Item Queue Cards
* **Decision:** Design stacked media cards for queued items displaying format icons, clean file stems, human-readable byte sizes, upfront estimated savings pills (`~40–80%↓`), live progress bars, single-item delete buttons `[ ✕ ]`, and an image before/after inspector trigger `[ 👁 ]`.
* **Why:** Users need granular visibility into multi-file batches. Global "Clear All" is insufficient when a user wants to drop a single accidental file from a 20-item queue.

---

## 6. Truthful Aggregate Batch Summary
* **Decision:** Display a prominent batch summary dock upon completion showing total processed items, aggregate gigabytes saved, overall compression percentage, and a primary `[ 📁 Open Output Folder ]` action.
* **Why:** Celebrating the user's tangible outcome (e.g., "Saved 1.05 GB (−86%) across 3 files") reinforces product value and provides an immediate next action.

---

## 7. Semantic Design Token System (`ui/theme.py`)
* **Decision:** Unify all visual properties under the Tukdify Obsidian Dark design tokens (`#0A0D14`, `#0E131F`, `#141A29`), Trust Blue (`#2563EB`), and Technical Cyan (`#06B6D4`).
* **Why:** Eliminates scattered, hardcoded hex values and ensures 100% visual consistency across all Tukdify ecosystem applications.

---

## 8. Desktop Floor & Accessibility Standard
* **Decision:** Enforce a strict minimum window bound of `880 × 640` px and optimize layout density specifically for `1366 × 768` budget creator laptops.
* **Why:** Desktop creator tools must function reliably on low-resolution hardware without clipped controls or awkward scrollbars. Strict WCAG AAA/AA text contrast ratios ensure readability.

---

## 9. Windows Shell & Packaging Standards
* **Decision:** Package as a standalone single-file binary (`Tukdify-MultiCompressor.exe`) and an Inno Setup installer with canonical Metal Silver Falcon ICO assets, `SetCurrentProcessExplicitAppUserModelID("Tukdify.MultiCompressor")`, and Explorer right-click integration.
* **Why:** Windows users expect native taskbar pinning, Start Menu integration, and right-click context menu shortcuts ("Compress with Tukdify").

---

## 10. Strict Engine Immutability
* **Decision:** Treat all compression engine modules (`video_compressor.py`, `audio_compressor.py`, `image_compressor.py`, `pdf_compressor.py`, `archive_compressor.py`, `ffmpeg_runner.py`) as frozen black-box routines.
* **Why:** The mathematical compression routines and FFmpeg wrappers are verified and bug-free. The UI overhaul is exclusively a presentation and interaction layer over `engine.compress_path()`.
