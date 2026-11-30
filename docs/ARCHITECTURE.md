# Architecture — proposed, not yet implemented

## First milestone

- **Frontend:** SvelteKit/Svelte 5 with TypeScript, using a static-compatible deployment.
- **Styling:** custom CSS, self-hosted fonts when licensing allows.
- **Corpus:** validated static JSON with explicit text/translation provenance.
- **Private data:** IndexedDB behind a versioned storage adapter; export/import in portable JSON.
- **Offline:** service worker/PWA after the basic mobile experience is reliable.
- **Sharing:** deterministic URL parameters with fragment IDs only.

All initial core functions should run without a backend, login, API key, or internet connection after assets are cached.

## Public Agora (future)

- Rust with Axum for a narrow public publishing and reading API.
- PostgreSQL for voluntarily public interpretations, relations, moderation metadata, and publication history.
- Pseudonymous identity options, spam controls, deletion, moderation and audit of publication consent.
- HTTPS reverse proxy and small European-hosted container deployment.

Do not introduce a backend solely because the language Rust is interesting. Rust/WASM may be considered if shared domain logic or measured needs justify it.

## Privacy and resilience

Browser storage is not a backup and may be cleared. Build import/export early; clearly explain device/browser boundaries. Never promise that "local first" alone guarantees complete privacy: browser extensions, shared devices, external AI providers, and published content present separate risks.

No analytics, third-party trackers, remote fonts, or automatic AI calls.

## Testing

Unit test selection/locking and serialization; integration test local persistence; manual and automated accessibility tests; Android mobile smoke test; offline test; verify shared URLs exclude private state.

## ADRs

Record irreversible or costly decisions in `docs/adr/`, especially storage, rights, publication protocol and future service boundaries.
