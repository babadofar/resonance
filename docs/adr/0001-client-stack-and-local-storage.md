# ADR-0001: Client stack and local storage for The First Encounter

- **Status:** Proposed
- **Date:** 2026-11-30
- **Deciders:** Project maintainer

## Context

The First Encounter must be mobile-first (Android before desktop), accessible, usable offline once its assets are cached, and complete without a backend, account, API key or AI (`docs/ARCHITECTURE.md`, `docs/ROADMAP.md` phase 1). Private notes must stay on the device and be exportable (`docs/PRIVACY.md`). A standalone HTML prototype has already been tested on Android.

Requirements this decision must satisfy:

- Static deployment with no server-side runtime.
- Small JavaScript payload and fast first render on mid-range Android phones.
- First-class semantic HTML and accessibility; no component library that dictates visual style.
- Durable local storage for a versioned notebook, with export/import.
- A clean separation of corpus records, selection rules, notebook persistence and presentation (`CLAUDE.md`).

## Options considered

### Frameworks

1. **SvelteKit (Svelte 5) + TypeScript, `adapter-static`.** Small runtime, compiled components, built-in routing and prerendering, good support for service workers.
2. **Vanilla HTML/TypeScript (evolve the prototype).** Minimal dependencies; routing, state, build tooling and testing would be hand-assembled.
3. **React/Next.js static export.** Large ecosystem; heavier runtime; static export has constraints; ecosystem pulls toward component libraries and analytics integrations.
4. **Astro with islands.** Excellent for mostly static content, but the encounter is interactive throughout (shuffle, locks, notes), which reduces the benefit.

### Local storage

1. **IndexedDB behind a versioned adapter.** Asynchronous, larger quotas, structured data, supports schema migrations.
2. **`localStorage`.** Simple, but synchronous, small quota, strings only, and awkward for revision history.
3. **OPFS/SQLite-WASM.** Powerful, but adds payload and complexity not needed for phase 1.

## Decision (proposed)

- Use **SvelteKit with Svelte 5 and TypeScript**, built with `adapter-static`, with custom CSS and self-hosted fonts (only where font licences allow).
- Keep **domain logic framework-free**: selection, locking, encounter serialisation and URL encoding live in plain TypeScript modules with unit tests and no Svelte imports.
- Store private data in **IndexedDB through a small storage adapter** that:
  - carries an explicit schema version and migration functions;
  - can fall back to an in-memory store when IndexedDB is missing or blocked (e.g. some private browsing modes), and says so truthfully in the UI;
  - exports and imports a portable, versioned JSON document.
- Add the service worker/PWA layer only after the basic mobile experience is reliable.
- Do not add analytics, remote fonts, or third-party scripts.

## Consequences

- Positive: small bundles; routing and prerendering come for free; domain logic stays portable (it could later move to Rust/WASM or be shared with a future Agora service without rewriting UI).
- Positive: the storage adapter isolates browser quirks and makes migration testable.
- Negative: adds a Node-based build toolchain compared to the single-file prototype.
- Negative: IndexedDB can be cleared by the browser or user; export/import is mandatory, not optional polish.
- Follow-up: a test suite (e.g. Vitest for domain logic, Playwright for flows and accessibility checks) and an Android smoke test must exist before phase 1 exits.

## Conditions for reconsideration

- Measured first-load or interaction performance on a target Android device fails acceptable thresholds.
- Svelte/SvelteKit introduces breaking changes that make static, offline deployment materially harder.
- The notebook's data volume or query needs (e.g. connection maps in phase 2) outgrow a simple IndexedDB adapter.
- The prototype, once preserved in the repository, shows that vanilla TypeScript would meet all requirements with less complexity.
