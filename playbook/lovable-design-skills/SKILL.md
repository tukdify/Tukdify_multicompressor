---
name: lovable-design-skills
description: High-polish UI/UX, modern SaaS aesthetics, atomic component design, and tactile micro-interaction patterns derived from Lovable design systems. Use when crafting interactive desktop components, segmented pill switches, dark obsidian card elevations, and frictionless drag-and-drop interfaces.
---

# Lovable Modern SaaS & Component Design Skills

This skill codifies modern SaaS UI patterns, atomic component engineering, dark mode visual depth, and tactile micro-interaction principles popularized by Lovable and top-tier creator products.

---

## 1. Core Principles

### A. Atomic Component Construction
- Build interfaces from the bottom up using small, single-responsibility, reusable components:
  $$\text{Tokens} \longrightarrow \text{Atoms (Pills, Badges, Inputs)} \longrightarrow \text{Molecules (Cards, Rows)} \longrightarrow \text{Organisms (Studio, Canvas)}$$
- Isolate component styling from parent container logic. Components must adapt gracefully to varying widths.

### B. Opinionated Style Vocabulary
- Avoid vague aesthetic directions like "modern" or "clean." Use precise, opinionated visual specifications:
  - **Surface Palette:** Obsidian deep dark surfaces (`#0A0D14`, `#0E131F`, `#141A29`) with subtle contrast layering.
  - **Border Hierarchy:** 1px subtle borders (`#1E293B`) that illuminate on hover (`#334155`) and glow on selection (`#2563EB`).
  - **Accents:** Electric Trust Blue (`#2563EB`) for dominant primary actions; Technical Cyan (`#06B6D4`) for metric badges and live reduction indicators.

### C. Segmented Radio Pill Switches
- Replace clunky dropdown menus (`QComboBox` / `CTkOptionMenu`) with tactile, 1-click segmented radio pills.
- **Micro-Interaction Rules:**
  - Inactive State: Dark inset background (`#141A29`), muted text (`#94A3B8`), subtle 1px border.
  - Hover State: Border brightens to `#334155`, text brightens to `#F8FAFC`.
  - Active / Checked State: High-visibility accent border (`#2563EB`), translucent accent background (`rgba(37,99,235,0.15)`), bold primary text (`#F8FAFC`).

### D. Tactile Interactive Micro-States
Every interactive component must provide instantaneous visual confirmation across 5 distinct states:
1. **Default:** Stable, calm, high-contrast readability.
2. **Hover:** 10–15% border brightening or surface tint.
3. **Active / Pressed:** Subtle scale or color shift.
4. **Focused:** High-visibility 2px accent outline.
5. **Disabled:** Reduced opacity (0.45) with non-interactive cursor.

---

## 2. Frictionless Ingestion & Dropzone Design

### Hero Dropzone Canvas Pattern
The empty state must be an active invitation to interact, not an empty container:
- **Visual Boundaries:** Dashed or translucent border (`2px dashed #334155`) with rounded corners (`radius: 12px`).
- **Drag-Hover Animation / Highlight:** When files are dragged over the window, the border immediately illuminates to solid `#2563EB` with a translucent blue overlay.
- **Multi-Format Format Pills:** Display supported badges prominently:
  `[ 🎬 Video (4K/HD) ]` `[ 🖼️ Image (JPEG/PNG/HEIC) ]` `[ 🎵 Audio ]` `[ 📄 PDF ]` `[ 📦 Files ]`
- **Dual Ingestion Triggers:** Include explicit "Browse Files" and "Browse Folder" buttons inside the dropzone for users who prefer standard file pickers over drag-and-drop.

---

## 3. Queue Card Architecture

### Per-Item File Row Structure
Each queued or active file must display information compactly without visual clutter:
```
┌─────────────────────────────────────────────────────────────────────────────┐
│ [🎬]  project_broll_4k.mp4       748 MB  →  94 MB    [ -87% ↓ ]  [ ✕ Remove]│
│       [██████████████████████████████████████████████] 100% ✓  [ 👁 Preview]│
└─────────────────────────────────────────────────────────────────────────────┘
```
- **File Type Icon:** Formatted colored badge (`🎬`, `🖼️`, `🎵`, `📄`, `📦`).
- **File Name & Size:** Bold file stem with human-readable original size.
- **Estimated / Actual Savings Pill:** Cyan badge (`~40–80%↓`) before compression; Emerald badge (`−87%`) upon completion.
- **Single-Item Delete Button:** Dedicated `[ ✕ ]` action on each row to remove individual items without clearing the entire queue.
- **Before/After Inspector:** Instant `[ 👁 ]` comparison trigger on completed image rows.

---

## 4. Modal Dialogs & Polish

- **Support & Ecosystem Dialogs:** Centered floating cards with smooth dismissal (`Esc` / backdrop click), one-click copy buttons for payment addresses, and immediate visual "Copied!" tooltips.
- **Lifetime Stats Dashboard:** Rich celebratory metrics card showing total lifetime files processed, gigabytes saved, and average compression efficiency.
