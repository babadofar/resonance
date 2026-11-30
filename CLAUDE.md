# Claude Code — Resonance

Follow `AGENTS.md`. This file is a short entry point, not a replacement for the project's philosophical specifications.

## Purpose

Build a contemplative, rigorously sourced environment for independent philosophical discovery, beginning with Heraclitus. The user experience matters more than language purity or framework novelty.

## Read first

1. `docs/MANIFESTO.md`
2. `docs/PRODUCT_VISION.md`
3. `docs/DESIGN_PRINCIPLES.md`
4. `docs/USER_EXPERIENCE.md`
5. `docs/SCHOLARLY_INTEGRITY.md`
6. `docs/ARCHITECTURE.md`
7. `docs/ROADMAP.md`

## Immediate milestone: The First Encounter

Create one beautiful, fast, mobile-first experience. Display verified fragments; allow randomization and per-fragment locking; offer an unobtrusive optional private note; defer third-party interpretations; ensure silent use is complete in itself.

Don't build accounts, feeds, AI chat, public APIs, or a database in this milestone.

## Implementation rules

- Keep components small and accessible; typography and spacing are part of the experience.
- Avoid arbitrary animation and time-based prompts.
- Separate corpus records, selection rules, notebook persistence, and presentation.
- Handle absent/blocked storage gracefully; offer export/import.
- Cite licenses and sources for corpus entries; if verification is unavailable, include placeholders explicitly marked as such rather than fabricated text.
- Write tests for selection, locking, storage versioning, and transitions.
- After each vertical slice, run tests/build and describe remaining limitations.
