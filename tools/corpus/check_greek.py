#!/usr/bin/env python3
"""Lint the Greek in corpus records for the mistakes that copy-paste and OCR
typically introduce. It reports; it never changes a file.

Checks, for `greek.text` (and Greek words in textual notes):
  * text not in Unicode NFC (e.g. oxia U+1F71 instead of tonos U+03AC, or
    decomposed accents), which breaks search and comparison;
  * Latin or Cyrillic look-alike letters inside a Greek word (Latin "o", "v",
    "a", Cyrillic "о" ...);
  * medial sigma "σ" at the end of a word, or final sigma "ς" inside a word;
  * unexpected characters (digits, Latin letters, control or private-use characters) in greek.text;
  * a `verified` record whose Greek is a [PLACEHOLDER].

Usage:
    python3 -I tools/corpus/check_greek.py [files...]   # default: corpus/heraclitus/*.json
Exit status 1 if any problem is found.
"""

import glob
import json
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Greek-looking letters from other scripts.
LOOKALIKES = set(
    "AaBEeHIiKkMNOoPpTXxYyvu"           # Latin
    "АаВЕеНІіКкМОоРрСсТХхУу"             # Cyrillic
)
# Characters expected in an edited Greek text besides Greek letters and spaces:
# punctuation, editorial signs (brackets, cruces, angle brackets, ellipsis).
ALLOWED_OTHER = set(" ,.;:·;’'ʼ᾽()[]⟨⟩<>{}†*…—–-«»“”‘!?")


def is_greek_letter(ch):
    return unicodedata.category(ch).startswith("L") and "GREEK" in unicodedata.name(ch, "")


def words(text):
    return re.findall(r"[^\s,.;:·;’'ʼ᾽()\[\]⟨⟩<>{}†*…—–\-«»“”‘!?]+", text)


def check_text(text, where, strict):
    problems = []
    if text.startswith("[PLACEHOLDER]"):
        return problems
    if unicodedata.normalize("NFC", text) != text:
        bad = sorted({c for c in text if unicodedata.normalize("NFC", c) != c})
        problems.append(f"{where}: not NFC ({', '.join('U+%04X %s' % (ord(c), unicodedata.name(c, '?')) for c in bad)})")
    for w in words(text):
        greek = [c for c in w if is_greek_letter(c)]
        if not greek:
            continue
        mixed = [c for c in w if c in LOOKALIKES]
        if mixed:
            problems.append(f"{where}: look-alike non-Greek letter(s) {mixed!r} in Greek word {w!r} "
                            f"({', '.join(unicodedata.name(c) for c in mixed)})")
        base = unicodedata.normalize("NFD", w)
        letters = [c for c in base if unicodedata.category(c).startswith("L")]
        if len(letters) > 1 and letters[-1] == "σ":
            problems.append(f"{where}: medial sigma σ at end of word {w!r} (expected ς)")
        if "ς" in letters[:-1]:
            problems.append(f"{where}: final sigma ς inside word {w!r}")
    if strict:
        odd = sorted({c for c in text
                      if not is_greek_letter(c)
                      and unicodedata.category(c) not in ("Mn",)
                      and c not in ALLOWED_OTHER})
        if odd:
            problems.append(f"{where}: unexpected character(s) "
                            + ", ".join("%r U+%04X %s" % (c, ord(c), unicodedata.name(c, "?")) for c in odd))
    return problems


def check_record(path):
    with open(path, encoding="utf-8") as f:
        rec = json.load(f)
    name = os.path.relpath(path, ROOT)
    problems = check_text(rec["greek"]["text"], f"{name} greek.text", strict=True)
    for i, note in enumerate(rec.get("textual_notes", [])):
        problems += check_text(note["text"], f"{name} textual_notes[{i}]", strict=False)
    if rec.get("review", {}).get("status") == "verified" and rec["greek"]["text"].startswith("[PLACEHOLDER]"):
        problems.append(f"{name}: verified record has placeholder Greek")
    return problems


def main(paths):
    paths = paths or sorted(glob.glob(os.path.join(ROOT, "corpus", "heraclitus", "*.json")))
    problems = [p for path in paths for p in check_record(path)]
    for p in problems:
        print(p)
    print(f"{len(paths)} record(s) checked, {len(problems)} problem(s).")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
