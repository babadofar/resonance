# Resonance

**A place to think, before being told what to think.**

Resonance is an open-source environment for encountering philosophy, beginning with the surviving fragments of Heraclitus. It invites readers to juxtapose fragments, notice tensions, ask their own questions, and—only when they choose—explore other interpretations.

The ambition is not to deliver philosophical answers. It is to cultivate the conditions for independent philosophical thought.

## The experience

1. Encounter one, two or three fragments without imposed commentary.
2. Remain with them, shuffle one or more, or capture an optional private thought.
3. When ready, choose to reveal textual context, scholarly readings, or other readers' interpretations.
4. Return to earlier encounters and reconsider a thought without erasing its history.
5. Optionally publish a contribution to the **Agora** (future phase).

There are no compulsory written answers, grades, engagement streaks, or popularity rankings. Silence is a legitimate outcome.

## Core principles

- **Encounter before explanation** — independent reflection is possible before commentary.
- **Reflection without obligation** — thoughts need not be recorded or justified.
- **Chance matters** — genuine random juxtaposition is always available.
- **Private by default** — personal notes remain on the device unless deliberately published.
- **Scholarship is traceable** — distinguish ancient text, translation, scholarly argument, reader contribution, and AI suggestion.
- **AI is optional** — any interlocutor should challenge thought, not replace it.
- **Progress is not compulsory** — the reader can leave at any point.

See [the manifesto](docs/MANIFESTO.md), [product vision](docs/PRODUCT_VISION.md), and [design principles](docs/DESIGN_PRINCIPLES.md).

## Where the project stands

The original standalone HTML prototype has been tested on Android. The next milestone is **The First Encounter**: a carefully designed, accessible, offline-capable, local-first web experience with a small verified Heraclitus corpus. It does not require user accounts, a backend, or AI.

The proposed production direction is **SvelteKit + TypeScript** for the client experience; **IndexedDB** for the private notebook; an optional **Rust/Axum** service and **PostgreSQL** for a later public Agora. These are engineering decisions subject to review—not philosophical commitments.

See [roadmap](docs/ROADMAP.md) and [architecture](docs/ARCHITECTURE.md).

## Development

Coding agents should read [AGENTS.md](AGENTS.md) and [CLAUDE.md](CLAUDE.md) before making changes.

The client is a static SvelteKit app at the repository root. It needs Node 22 or later.

```sh
npm install
npm run dev                               # dev server; shows draft records, marked "Draft"
npm run dev -- --host                     # the same, reachable from a phone on your network
npm test                                  # unit tests, including validation of the real corpus
npm run check                             # type checking
npm run build                             # public build in build/: verified records only
RESONANCE_INCLUDE_DRAFTS=1 npm run build  # build including drafts, for checking on a device
```

Code layout:

- **Corpus:** `corpus/heraclitus/*.json`, validated at build time against `corpus/schema/fragment.schema.json` (ADR-0003). An invalid record fails the build.
- **Domain logic:** plain TypeScript with no framework code, in `src/lib/encounter/` (selection and locking) and `src/lib/corpus/` (types and validation).
- **Presentation:** `src/lib/components/` and `src/routes/`.
- **Authoring tools:** see [tools/corpus/README.md](tools/corpus/README.md).

Contributions should preserve philosophical autonomy, accessibility, privacy, and textual integrity. Do not add AI-generated "original Greek" or unverified quotations to the corpus.

## Source and rights

Kahn's *The Art and Thought of Heraclitus* (1979) is a major methodological inspiration—particularly linguistic density and resonance—but its translations and commentary are **not** assumed freely reusable. Corpus entries must include provenance, numbering systems, translation credit, and rights status. See [scholarly integrity](docs/SCHOLARLY_INTEGRITY.md).

## License

- **Software:** [Apache License 2.0](LICENSE).
- **Documentation and project-authored corpus material:** [CC BY-SA 4.0](LICENSE-docs).
- **Third-party Greek texts and translations:** per-record rights, recorded in each corpus entry.
- **Reader contributions (future Agora):** to be decided.

Do not assume that the software, corpus, or scholarly translations all share the same license. See [ADR-0002](docs/adr/0002-licensing-per-layer.md).
