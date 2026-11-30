# Instructions for coding agents

Read `README.md`, `docs/MANIFESTO.md`, `docs/DESIGN_PRINCIPLES.md`, `docs/USER_EXPERIENCE.md`, and `docs/SCHOLARLY_INTEGRITY.md` before implementing features.

## Priority order

1. Philosophical autonomy and reader dignity.
2. Accuracy and provenance of scholarly material.
3. Accessibility, mobile ergonomics, privacy, and data durability.
4. Clarity and maintainability.
5. Technical novelty.

## Non-negotiables

- Never force reflection, registration, disclosure, social interaction, or AI usage.
- Do not reveal or suggest interpretations by default on first encounter.
- Preserve genuine random selection as an explicit option; don't silently optimize for "relevance".
- Keep private reflections in client storage. Any transmission needs an explicit user-initiated action.
- No analytics, trackers, third-party fonts, ads, gamification, or engagement nudges.
- Do not invent Greek texts, fragment attributions, translations, page numbers, or academic references.
- Label interpretive claims by provenance; don't present disputed philology as fact.
- Keep the complete non-AI encounter usable offline.
- Export and import private data before depending on browser storage for important content.

## Engineering approach

- Implement thin vertical slices. Do not prematurely create auth, a service mesh, or Kubernetes.
- Prefer SvelteKit, TypeScript, static deployment and IndexedDB for the initial experience.
- Add Rust/Axum only when public sharing introduces a concrete backend need.
- Use semantic HTML, keyboard navigation, visible focus states, reduced-motion support, and high contrast.
- Test touch interaction and browser persistence on Android.
- Include tests for random selection constraints, locked fragments, notebook serialization, and privacy boundaries.
- Document meaningful architecture decisions in `docs/adr/`.

## Before opening a PR

Explain what philosophical interaction is improved, how it was tested, what user data moves (if any), which sources support new corpus material, and which tradeoffs remain.
