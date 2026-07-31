# Changelog

Notable changes to the Figma agent skills catalogue. Dates are release dates on `main`.

## 2026-07-31

### Added

- `build-primitive` — Spec or build one reusable component primitive with anatomy, variants, states, accessibility expectations, and a composite-spec gate.
- `design-first-ui-prompting` — Convert a vague UI request into a structured, Figma-ready prompt (goal, layout, type, color, content, states, constraints, negative prompt).
- `improve-ui` — Evidence-gated audit of one surface returning up to three supported findings, each with contract, evidence, and correction. Boundaries declared against `follow-ds-guidelines`, `heuristic-evaluation`, and `visual-consistency-check`.
- `layout` — Diagnose and improve reading order, grouping, hierarchy, spacing rhythm, density, and adaptation without replacing the design's identity.
- `polish` — Final launch-ready refinement pass that preserves concept and scope. Boundaries declared against `site-launch-checklist` and `dev-handoff-prep`.

### Changed

- `design-crit` — Rewritten around output modes, a visible-evidence standard, P0–P3 severity, and a five-finding cap. Existing installs keep the same skill name.
- `design-brief-generator` — Rewritten around discovery discipline, a scope gate, and a confirmed brief structure. Existing installs keep the same skill name.
- `skills-lock.json` — Regenerated to cover the full catalogue (62 skills), including entries that had drifted out of sync.

The five new skills and the two rewrites form one pipeline: brief → prompt → primitive → layout → improve → critique → polish.
