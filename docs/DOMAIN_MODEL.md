# Domain model (conceptual, framework-agnostic)

## Entities and value objects

**Fragment** — Stable ID, author, references to editions, text witnesses, Greek reading(s), attributed translations, rights, scholarly status.

**Encounter** — Immutable selection/order of fragment IDs, mode (`random`, `curated`, or `relational`), optional creation time, locks as transient UI state. An encounter need not imply a written response.

**Reflection** — Local, user-owned note or question attached to an encounter. Drafts and revisions are permitted; publishing is a different operation.

**Resonance** — A proposed relationship among fragments, explicitly attributed to a reader, scholarly source, or AI. This is an interpretive claim rather than an objective fact.

**Disclosure** — A reader-controlled action allowing external perspectives to become visible. It is not a grade or reward.

**Publication** (future) — Explicit consent to copy a chosen reflection/resonance into the public Agora. Contains publication time and editing/withdrawal policy.

## Boundaries

- The corpus is source-reviewed shared data.
- The private notebook lives on the user's device.
- The public Agora is a distinct bounded context with moderation and consent.
- AI interlocutors are optional external participants, never authoritative sources of primary text.

## Invariants

- No repeated fragment IDs within an encounter.
- Locked fragments survive shuffling unchanged.
- A random encounter must not silently use relevance ranking.
- Private notebook data cannot be embedded in shareable URLs or sent to the server without explicit action.
- Resonance claims always have provenance.

## Non-goal

Do not model "correctness of interpretation" as a score.
