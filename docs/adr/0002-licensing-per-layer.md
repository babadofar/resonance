# ADR-0002: Licensing per layer

- **Status:** Accepted for software (Apache-2.0), documentation and project-authored corpus material (CC BY-SA 4.0), 2026-11-30. Reader contributions remain open. This document is not legal advice.
- **Date:** 2026-11-30
- **Deciders:** Project maintainer

## Context

The README states that licence selection is pending and that the software, corpus and scholarly translations may not share one licence. `docs/SCHOLARLY_INTEGRITY.md` requires rights to be recorded independently for each text and translation, and notes that ancient authorship does not place modern editions or translations in the public domain.

The repository will contain material with very different origins:

| Layer | Examples | Who holds rights |
|---|---|---|
| Software | Svelte components, TypeScript, tests, build config | Project contributors |
| Project documentation | Manifesto, design docs, ADRs | Project contributors |
| Corpus metadata | IDs, references, review status, notes written by the project | Project contributors |
| Greek texts | Fragment readings from a specific edition | Depends on the edition; the edition's editorial choices may be protected |
| Translations | English renderings | Each translator/publisher, unless original to the project |
| Reader contributions (future Agora) | Published reflections | Each reader |

One licence cannot honestly cover all of these, so this ADR sets a licence per layer and a rule for third-party material.

## Options considered

### Software

1. **AGPL-3.0** — guarantees that hosted modifications of a future Agora service stay open; can discourage reuse in some institutions.
2. **MPL-2.0** — file-level copyleft; modified files stay open while allowing wider reuse.
3. **MIT or Apache-2.0** — maximum reuse, including closed derivatives; Apache-2.0 adds an explicit patent grant.

### Documentation and project-authored corpus metadata

1. **CC BY-SA 4.0** — attribution and share-alike; matches the "shared inheritance" framing in the manifesto.
2. **CC BY 4.0** — attribution only.
3. **CC0** — public-domain dedication; makes metadata maximally reusable by other scholarly projects.

### Third-party Greek texts and translations

No project-wide licence can be applied. Each record must carry its own rights statement.

## Decision (proposed)

- **Software: Apache-2.0** *(accepted by the maintainer, 2026-11-30)*. Chosen over AGPL-3.0 for broad reuse and its explicit patent grant; hosted Agora derivatives are therefore not required to publish modifications.
- **Documentation: CC BY-SA 4.0** *(accepted, 2026-11-30)*.
- **Project-authored corpus metadata and project-authored translations: CC BY-SA 4.0** *(accepted, 2026-11-30; chosen over CC0 to keep derivatives open under the same terms)*.
- **Third-party texts and translations:** licensed only as stated in each record's `rights` field (see ADR-0003). Records with unknown or unresolved rights stay in `draft` status and are excluded from public randomisation and from the built site.
- **Reader contributions:** deferred to the Agora phase; must be decided before any public submission opens.
- Top-level `LICENSE` (Apache-2.0, software) and `LICENSE-docs` (CC BY-SA 4.0, documentation and project-authored corpus material) are in place. When the corpus is created, add a `corpus/README` explaining that per-record rights take precedence over any repository-level licence.
- Contributors agree to these terms through a short `CONTRIBUTING.md` statement (Developer Certificate of Origin sign-off), not a copyright-assignment CLA.

## Consequences

- Positive: each layer's reuse terms are explicit; the corpus can include material under different terms without misrepresenting it.
- Positive: draft-gating stops unverified rights from shipping by accident.
- Negative: more than one licence file and a per-record rights field add administrative work.
- Negative: share-alike terms on docs/metadata may limit incorporation into some proprietary works (intended).
- Open: the first rights-cleared source for Greek text and translations is still undecided (ROADMAP phase 0). Candidates should be judged on documented licence terms, not on age alone.

## Conditions for reconsideration

- The Agora design creates a concrete need for network copyleft (pushes towards AGPL-3.0) or for broader institutional adoption (pushes towards permissive terms).
- A partner institution or translator offers material under terms incompatible with share-alike.
- Legal review identifies problems with any choice above.
