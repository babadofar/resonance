# Corpus authoring tools

Standard-library Python 3 only. Run with `python3 -I` from the repository root.

## Where the Greek comes from

Arthur Fairbanks, *The First Philosophers of Greece* (London, 1898), prints every Heraclitus fragment in Greek. He keeps Bywater's numbering (p. 32 n.) and follows Bywater's text, with differences recorded in his notes. He also gives sources, critical notes and an English translation. Project Gutenberg's eBook #78670 is a human-proofread Unicode transcription of this book, and it keeps the printed page numbers. The Internet Archive scan `firstphilosopher00fair` maps those page numbers one to one, so every draft record links to the page image it must be checked against.

The proofread text is very good but not perfect. For example, the note to fr. 2 reads "p. 540. (and elsewhere)" where the scan has "p. 540, (and elsewhere)". So **every record still needs a check against the scan**.

## Workflow

```sh
# 1. (Only when refreshing the snapshot.) Download the HTML into its own folder and extract it.
python3 -I tools/corpus/extract_fairbanks.py /path/to/pg78670-images.html corpus/sources/fairbanks-1898-heraclitus.json

# 2. Make a draft record. Add --dk only if you have read the DK number in a source.
python3 -I tools/corpus/new_fragment.py --fairbanks 2 --dk "22 B 1"
python3 -I tools/corpus/new_fragment.py --fairbanks 2 --print      # preview only

# 3. Check the Greek in all records for copy-paste damage.
python3 -I tools/corpus/check_greek.py

# Tests
python3 -I -m unittest discover -s tools/corpus -v
```

`new_fragment.py` refuses, and explains why, when:

- a number is a cross-reference (for example 56 = 45);
- Fairbanks prints the fragment under a combined number (41-42, 53-54, 74-76, 108-109);
- he gives no Greek (98, 99, 120, 128, …);
- the snapshot flags the fragment for checking (19, 34, 53).

Assemble these records by hand.

What it never does:

- infer DK or Kahn numbers;
- copy Fairbanks's commentary, which is interpretation;
- mark anything other than `draft`.

## Using another edition

If a record's Greek comes from another edition (for example Diels 1922), type it by hand from the page image. Then run `check_greek.py`, which catches Latin or Cyrillic look-alike letters, non-NFC accents (oxia instead of tonos), wrong sigma forms and stray characters. The editions differ in wording and spelling, so `greek.source` must always name the edition the text was actually copied from.
