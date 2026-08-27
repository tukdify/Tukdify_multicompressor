# Changelog

All notable changes to **Tukdify MultiCompressor** will be documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.1.0] - 2026-08-27

### Added
- **Interactive Control Pointer Feedback:** Added hand pointer (`cursor="hand2"`) and hover state highlights across all preset cards, action buttons, mode switches, quick limit pills, sliders, and modal dialog actions.
- **Support Modal Tabs & High-Contrast QR:** Redesigned the Support dialog to feature segmented tabs for UPI (India) and Binance Pay with scan-friendly, aspect-ratio preserved QR codes within high-contrast quiet-zone cards.
- **Dedicated UPI Action:** Added quick Copy UPI ID button with 1.8-second visual confirmation.
- **Binance Pay Direct Scan:** Dedicated Binance Pay panel with instructions for instant mobile scanning (removed raw crypto address strings).

### Fixed
- **History Data Integrity:** Resolved duplicate history logging bug by establishing single authoritative writes in the compression engine layer. Exactly 1 compression run now writes exactly 1 history record, while repeated legitimate runs create separate timestamped entries.
- **Preset Full-Card Click Target:** Whole-card hit target implemented for Quick Preset cards. Clicking anywhere on the card (title, description, radio, or padding) now immediately activates the preset.
- **Windows High-DPI Dialog Sizing:** Implemented a rigid 3-tier layout across all modal dialogs (History, Settings, Support, Follow, About) with fixed headers, responsive scrollable bodies, and docked footers, preventing button clipping across 100%, 125%, and 150% scaling.
- **Keyboard Dismissal:** Added smooth Esc keyboard dismissal and automatic focus grabbing across all modal windows.

### Changed
- **Windows UX & Visual Cohesion:** Polished canvas contrast, queue item spacing, and batch dock metrics for Windows 10/11 environments.
- Supersedes v1.0.0 with full backwards compatibility.

---

## [1.0.0] - 2026-08-26

### Added
- **Initial Release:** Hybrid Studio architecture with multi-format compression for Videos (H.264/FFmpeg), Images (JPEG/PNG/WebP/HEIC), Audio (MP3/AAC), PDF downsampling, and 7Z/ZIP archives.
- **Target Size Solver:** Mathematical bisection solver for email limits and government upload forms (KB/MB).
- **Quality Inspector:** Built-in Before/After side-by-side quality comparator.
- **Windows Packaging:** Standalone portable executable and Inno Setup installer.
