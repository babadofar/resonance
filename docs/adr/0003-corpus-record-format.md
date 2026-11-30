# ADR-0003: Corpus record format

- **Status:** Proposed
- **Date:** 2026-11-30
- **Deciders:** Project maintainer

## Context

`docs/SCHOLARLY_INTEGRITY.md` defines a *minimum corpus record* and a shorter list of *suggested data fields*. The two do not match: the suggested fields omit textual variants, source URL/bibliography, and reviewer/date. `docs/DOMAIN_MODEL.md` requires stable IDs independent of printed numbering, and the application must be able to exclude draft entries from public randomisation.

The corpus is shared, reviewed data shipped with a static site (ADR-0001), so it needs a format that is readable in code review, validated at build time, and versioned in git.

## Options considered

1. **One JSON file per fragment, validated against a JSON Schema** — readable diffs per fragment, easy review, standard validation tooling.
2. **A single large JSON or YAML file** — simple to load, but noisy diffs and merge conflicts.
3. **TEI XML** — the scholarly standard for encoding texts; much heavier to author and parse for a phase 1 corpus of tens of fragments.
4. **A database** — excluded by the First Encounter scope (`CLAUDE.md`).

## Decision (proposed)

Store each fragment as `corpus/heraclitus/<id>.json`, validated at build time by a JSON Schema in `corpus/schema/fragment.schema.json` and by a TypeScript type generated from (or checked against) that schema. The build fails on any invalid record.

### Record shape

```jsonc
{
  "schema_version": 1,
  "id": "her-0001",                    // stable, project-assigned; never reused
  "author": "Heraclitus",
  "references": {
    "dk": "22 B__",                    // Diels–Kranz, when applicable; verified only
    "kahn": null,                      // set only after verification; never inferred from DK
    "other": []                        // e.g. [{ "system": "Marcovich", "ref": "..." }]
  },
  "greek": {
    "text": "…",                       // exactly as in the cited edition
    "source": {
      "edition": "…",                  // full bibliographic reference
      "page_or_section": "…",
      "url": null
    },
    "rights": { "status": "…", "statement": "…", "licence": null }
  },
  "translations": [
    {
      "lang": "en",
      "text": "…",
      "translator": "…",
      "publication": "…",
      "year": null,
      "source_url": null,
      "rights": { "status": "…", "statement": "…", "licence": null },
      "is_paraphrase": false           // paraphrases must never be shown as quotations
    }
  ],
  "textual_notes": [
    { "kind": "variant | attribution | uncertainty", "text": "…", "source": "…" }
  ],
  "review": {
    "status": "draft | verified | withdrawn",
    "reviewed_by": null,
    "reviewed_on": null,               // ISO date
    "notes": ""
  },
  "history": [
    { "date": "YYYY-MM-DD", "change": "…" }   // corrections; git holds the full diff
  ]
}
```

`rights.status` is one of `public_domain`, `licensed`, `permission_granted`, `project_original`, or `unknown`.

### Rules enforced by validation and tests

1. `id` values are unique across the corpus and match the filename.
2. A record may be `verified` only if Greek text, its source, at least one translation, and every included text's `rights.status` are present and not `unknown`, and if `reviewed_by` and `reviewed_on` are set.
3. Public randomisation and the built site include **only `verified` records**. Draft records may be loaded in a development build, clearly marked.
4. DK and Kahn references are separate fields; no code derives one from the other.
5. Placeholder text in drafts must be visibly marked (e.g. starts with `[PLACEHOLDER]`), and validation rejects placeholders in `verified` records.
6. `schema_version` changes require a migration note in this ADR or a later one.

## Consequences

- Positive: makes the minimum record in `SCHOLARLY_INTEGRITY.md` checkable by machine, and resolves its mismatch with the suggested field list.
- Positive: per-file diffs make scholarly review and corrections easy to audit.
- Positive: draft-gating supports the rights policy in ADR-0002.
- Negative: more verbose than a flat list; authoring tooling (or a template) will help.
- Negative: not TEI; a later export to TEI may be needed for scholarly interoperability.
- Follow-up: update `docs/SCHOLARLY_INTEGRITY.md` "Suggested data fields" to point to this schema.

## Conditions for reconsideration

- The corpus grows to multiple authors and thousands of records, where a single build-time bundle or per-file layout becomes slow.
- Scholarly partners require TEI or another standard as the source of truth.
- Phase 3 (lexical and literary resonance exploration) needs token-level annotation that this structure cannot express cleanly.
