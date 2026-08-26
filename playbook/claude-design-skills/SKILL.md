---
name: claude-design-skills
description: Comprehensive product design, visual hierarchy, progressive disclosure, and desktop UX principles derived from Anthropic and Claude design systems. Use when architecting desktop tools, structuring information hierarchy, designing calm focused interfaces, and establishing semantic design tokens.
---

# Claude Product Design & Desktop UX Skills

This skill codifies the core user-experience methodology, cognitive design principles, and visual hierarchy standards established by Claude product design and Anthropic design systems, adapted specifically for high-performance desktop creator utilities.

---

## 1. Core Principles

### A. Ground in the Subject (Invisibility of Technology)
- **Do not design generic software.** Never create generic dashboard widgets, decorative filler metrics, or superficial animations that distract from the user's primary task.
- The interface must directly reflect the physical reality of the user's workflow:
  $$\text{Input Ingestion} \longrightarrow \text{Intent / Quality Target} \longrightarrow \text{Execution & Progress} \longrightarrow \text{Inspection & Output}$$
- Every pixel, border, card, and label must have an explicit functional justification.

### B. Structure is Information
- Visual hierarchy guides cognitive processing:
  1. **Primary Landmark (Dominant CTA):** Exactly one high-visibility focal point (e.g., `Compress All` / `Generate Shorts`).
  2. **Secondary Controls:** Segmented mode switches, preset selectors, and input parameters grouped into logical cards.
  3. **Tertiary / Deep Controls:** Granular overrides hidden behind clean progressive disclosure accordions.
- Use whitespace and surface depth rather than heavy divider lines to separate distinct logical areas.

### C. Progressive Disclosure
- Novices and quick-task users should see **at most 3–4 intuitive controls** to complete their job.
- Power users must have instant access to granular parameters (CRF, resolution override, audio bitrate, DPI, thread count) via non-intrusive collapsible drawers (`▸ Advanced Tuning`).
- Advanced settings must default to safe, mathematically sound presets so the app remains foolproof for beginners.

### D. Semantic Design Token Architecture
- Every visual property (colors, text sizes, border radii, padding, control heights) must derive from a single, centralized source of truth (`ui/theme.py`).
- **Zero ad-hoc styling:** Never scatter inline hex codes, arbitrary font sizes, or random padding values across widget classes.

```python
# Semantic Token Hierarchy Reference
BG_CANVAS         = "#0A0D14"  # Main window background
SURFACE_STUDIO    = "#0E131F"  # Control studio panel
SURFACE_CARD      = "#141A29"  # Component cards, wells, queue rows
SURFACE_ELEVATED  = "#1A2236"  # Popups, tooltips, dialogs

BORDER_SUBTLE     = "#1E293B"  # Inactive structural borders
BORDER_HOVER      = "#334155"  # Hovered element borders
BORDER_ACTIVE     = "#2563EB"  # Focused / active input borders

TEXT_PRIMARY      = "#F8FAFC"  # High-contrast titles, values, primary buttons
TEXT_MUTED        = "#94A3B8"  # Secondary labels, helper hints, unit tags
TEXT_HINT         = "#64748B"  # Subtitles, timecodes, reduction estimates
```

### E. Honest & Actionable Status Communication
- **Never report generic failures.** Replace `Error: Failed` with root-cause diagnostic feedback (e.g., `✗ file is locked or in use`, `✗ disk full`, `✗ zero-byte file`).
- **Live Progress Integrity:** Progress bars must reflect actual processing time or byte completion, never fabricated timers or looping placeholder animations.
- **Safe Fallbacks:** When a compression run produces a file larger than the source, the engine must safely preserve the original and honestly indicate `✓ original kept (already optimal)`.

---

## 2. Desktop Ergonomics & Accessibility (a11y)

1. **Strict Contrast Standards:**
   - Text on dark backgrounds must achieve WCAG AAA for primary text ($\ge 7:1$) and WCAG AA for secondary text ($\ge 4.5:1$).
   - Never use low-contrast washed-out grays for essential interactive labels.
2. **Focus Visibility & Keyboard Flow:**
   - Every interactive control must feature a distinct 2px focus ring (`#2563EB`).
   - Logical tab traversal order: Ingestion $\rightarrow$ Preset / Mode $\rightarrow$ Target Size $\rightarrow$ Output Path $\rightarrow$ Primary CTA.
3. **Screen Resolution Constraints:**
   - **Baseline Budget Laptop Floor:** Target `1366 × 768` screen resolution with 100% and 125% OS scaling.
   - **Strict Window Floor:** Minimum bound `880 × 640` px (`minsize(880, 640)`).
   - Expand gracefully to `1920 × 1080` (Full HD) and high-DPI displays.
4. **Accessible Iconography:**
   - Every icon-only button (e.g., delete `✕`, preview `👁`, open folder `↗`) must have an explicit `setToolTip` and descriptive accessible label.

---

## 3. Desktop Application Lifecycle

```mermaid
stateDiagram-v2
    [*] --> EmptyReadyState: Application Launch
    EmptyReadyState --> IngestionState: Files Dropped / Selected
    IngestionState --> IngestionState: Adjust Preset / Target Size
    IngestionState --> ProcessingState: Click 'Compress All'
    ProcessingState --> CompletedState: All Jobs Finished
    ProcessingState --> CancelledState: User Clicks 'Stop'
    ProcessingState --> PartialErrorState: Error on Subset of Files
    CancelledState --> IngestionState: Reset / Reconfigure
    CompletedState --> IngestionState: Add More / Clear Queue
```

- **Empty State:** Illustrated dropzone with format support pills and clear drag-and-drop invitation.
- **Processing State:** Disabled inputs, live per-item progress bars, and high-visibility Stop/Cancel action.
- **Completed State:** Comprehensive batch summary (total MB saved, % reduction, time elapsed), 1-click "Open Output Folder" CTA, and before/after comparison tool.
