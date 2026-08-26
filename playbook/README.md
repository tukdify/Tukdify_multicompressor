# Tukdify MultiCompressor Design Playbook

This directory houses the complete design methodology, visual system, component patterns, and UX architecture used to design and build **Tukdify MultiCompressor** at the benchmark quality level of the **Tukdify Creator Ecosystem** (matching **Tukdify Clips** and **Tukdify Video Downloader**).

---

## 📁 Directory Structure & Provenance

```
playbook/
├── README.md                           # This index & design synthesis guide
├── claude-design-skills/
│   └── SKILL.md                        # Anthropic & Claude product design principles
├── lovable-design-skills/
│   └── SKILL.md                        # Lovable modern SaaS & atomic component patterns
└── tukdify-multicompressor-design/
    └── SKILL.md                        # Official authoritative design skill for MultiCompressor
```

### Skill Collection Overview

| Skill | Origin / Provenance | Authority Level | Focus Area |
| :--- | :--- | :--- | :--- |
| **`claude-design-skills`** | Anthropic / Claude Design Systems & Product Guidelines | Foundational (Level 3) | Cognitive hierarchy, progressive disclosure, calm focused interfaces, WCAG accessibility, and honest diagnostic feedback. |
| **`lovable-design-skills`** | Lovable Modern SaaS & Component Design Patterns | Foundational (Level 3) | Atomic component architecture, segmented pill controls, tactile micro-states, dark obsidian elevation, and hero dropzone canvas. |
| **`tukdify-multicompressor-design`** | Tukdify Ecosystem Design Specification (Clips + MultiCompressor) | **Authoritative (Level 1 & 2)** | Canonical Tukdify tokens (`ui/theme.py`), Metal Silver Falcon branding, two-column Studio/Canvas layout, Target-Size solver UX, and Windows packaging standards. |

---

## 🏛️ Design Principle Hierarchy

When making design, layout, or implementation decisions, strictly adhere to this five-tier hierarchy:

```
┌─────────────────────────────────────────────────────────────┐
│ LEVEL 1: Tukdify Brand Rules                                │
│ (Metal Silver Falcon, Cyan Eye, Obsidian Theme, Privacy)    │
├─────────────────────────────────────────────────────────────┤
│ LEVEL 2: Tukdify Clips Design Language                      │
│ (2-Column Studio/Canvas, Top Nav, Support & Follow Modals)  │
├─────────────────────────────────────────────────────────────┤
│ LEVEL 3: Claude & Lovable Design Principles                 │
│ (Progressive Disclosure, Atomic Tokens, Segmented Pills)    │
├─────────────────────────────────────────────────────────────┤
│ LEVEL 4: MultiCompressor-Specific Workflows                 │
│ (Target-Size KB/MB Solver, Before/After Image Inspector)   │
├─────────────────────────────────────────────────────────────┤
│ LEVEL 5: Framework Constraints                              │
│ (CustomTkinter / Tkinter thread-safety & geometry bounds)    │
└─────────────────────────────────────────────────────────────┘
```

> **Conflict Resolution Rule:** If any lower-level principle conflicts with a higher-level rule (for example, a generic web CSS pattern vs. a native CustomTkinter desktop constraint), the higher level **always takes precedence**.

---

## 🎯 How to Use This Playbook

1. **Before writing UI code:** Review [`playbook/tukdify-multicompressor-design/SKILL.md`](tukdify-multicompressor-design/SKILL.md) for canonical colors, fonts, geometry, and component layout rules.
2. **When building interactive components:** Consult [`playbook/lovable-design-skills/SKILL.md`](lovable-design-skills/SKILL.md) for micro-interaction states, pill styling, and dropzone highlights.
3. **When organizing information hierarchy:** Consult [`playbook/claude-design-skills/SKILL.md`](claude-design-skills/SKILL.md) for progressive disclosure and cognitive simplicity.
4. **Engine Invariant Rule:** Never modify the underlying mathematical compression algorithms in `src/compressor/`. The UI redesign is purely an ergonomic presentation and control layer over the verified engine.
