# Scholarly integrity and corpus policy

## Intellectual starting point

Charles H. Kahn's *The Art and Thought of Heraclitus* (1979) motivates our attention to literary resonance and linguistic density. The book is a scholarly influence, **not** a license to reproduce its translations, notes, or distinctive arrangement.

## Minimum corpus record

Each published fragment should include:

- Stable internal ID independent of printed edition numbering.
- Greek text and precise edition/source used.
- Diels–Kranz reference when applicable; Kahn reference only after verification.
- English translation with translator, publication, year, and documented reuse rights.
- Textual variants and uncertainty/attribution notes where relevant.
- Exact provenance and source URL or bibliography.
- Review status and reviewer/date for verified records.

## Rules

1. No generated reconstruction of unattested original Greek.
2. No fabricated citations, attribution numbers, or manuscript claims.
3. Never label a paraphrase as a quotation.
4. Separate translation from interpretation.
5. Record rights for each text and translation independently; ancient authors being out of copyright does not put modern editions and translations in the public domain.
6. Mark uncertain or disputed material rather than concealing uncertainty.
7. Maintain version history and corrections.
8. Do not silently conflate DK and Kahn numbering.

## Initial implementation

Start with a *small* manually checked selection, not a speculative "complete corpus". If reliable source or reuse rights cannot be established, keep a record in draft status and do not publish its text as verified.

## Suggested data fields

`id`, `author`, `dk_reference`, `kahn_reference`, `greek`, `greek_source`, `translations[]`, `textual_notes`, `rights`, `review_status`.

The application should be able to exclude draft/unverified entries from public randomization.
