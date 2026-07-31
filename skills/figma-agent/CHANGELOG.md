# Changelog

Notable changes to the Figma agent skills catalogue. Dates are release dates on `main`.

## 2026-07-31

### Added

- [`build-primitive`](build-primitive/) — Spec or build one reusable component primitive (buttons, inputs, dialogs, menus, tabs, cards, tables, and other foundation pieces).
  - Decision gate prefers extending an existing library component over inventing a new primitive.
  - Classifies every primitive (Presentational, Action, Form, Overlay, Composite); composites must be specced and confirmed before building.
  - Fixed spec structure: anatomy, variants by role, states, content rules, accessibility expectations, responsive behavior, and separate Figma Design notes vs Figma Make behavior.
- [`design-first-ui-prompting`](design-first-ui-prompting/) — Convert a vague UI request into a structured, Figma-ready prompt for Figma Agent or Figma Make.
  - Full prompt skeleton: goal, Figma context, layout, type, color, content, states, interaction, constraints, and a negative prompt.
  - Output modes distinguish "write the prompt" from "apply the prompt"; at most three clarifying questions, asked only when they change the design.
  - Requires naming what to preserve and what not to touch before generation.
- [`improve-ui`](improve-ui/) — Evidence-gated audit of one coherent surface that returns up to three supported improvement findings.
  - A finding must have contract, evidence, and correction; taste-only or product-decision-dependent candidates are rejected.
  - Reconstructs the local design language first; absence of documentation is not a finding.
  - Boundaries declared against `follow-ds-guidelines`, `heuristic-evaluation`, and `visual-consistency-check`.
- [`layout`](layout/) — Diagnose and improve reading order, grouping, hierarchy, spacing rhythm, density, and adaptation without replacing the design's identity.
  - Classifies the surface by visitor mode (Persuade, Operate, Read, Native) before recommending structure.
  - Requires a spatial thesis before changes and a squint-test verification after them.
  - Structural responsive behavior over viewport-only optimization.
- [`polish`](polish/) — Final launch-ready refinement pass over spacing, alignment, type, color, state coverage, copy, and coherence.
  - Triage order: blocked primary task → missing states → hierarchy/system drift → visual consistency → small details.
  - Preserves the incumbent visual world and scope; defers to critique or shape passes when the concept is wrong.
  - Boundaries declared against `site-launch-checklist` and `dev-handoff-prep`.

### Changed

- [`design-crit`](design-crit/) — Rewritten around output modes, a visible-evidence standard, P0–P3 severity, and a five-finding cap. Existing installs keep the same skill name.
- [`design-brief-generator`](design-brief-generator/) — Rewritten around discovery discipline (at most three questions per round), a scope gate, and a confirmed brief structure. Existing installs keep the same skill name.
- `skills-lock.json` — Regenerated to cover the full catalogue (62 skills), including entries that had drifted out of sync.

The five new skills and the two rewrites form one pipeline: brief → prompt → primitive → layout → improve → critique → polish.
