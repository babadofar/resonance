#!/usr/bin/env python3
"""Create a *draft* corpus record from the Fairbanks 1898 source snapshot.

The Greek text, the Fairbanks translation, the sources and the critical notes
are copied verbatim from corpus/sources/fairbanks-1898-heraclitus.json (made by
extract_fairbanks.py). Fairbanks's interpretive commentary is never copied.
The record is always `draft`: a person must compare it with the page images
(linked in the record) before it can be marked verified.

The Diels–Kranz number is never inferred. Pass --dk only if you have read it in
a source (e.g. the concordance or the fragment heading in Diels's edition).

Usage:
    python3 -I tools/corpus/new_fragment.py --fairbanks 1 [--dk "22 B 50"] [--id her-0002]
    python3 -I tools/corpus/new_fragment.py --fairbanks 1 --print   # show, don't write
"""

import argparse
import datetime
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SNAPSHOT = os.path.join(ROOT, "corpus", "sources", "fairbanks-1898-heraclitus.json")
CORPUS_DIR = os.path.join(ROOT, "corpus", "heraclitus")

EDITION = ("Arthur Fairbanks, The First Philosophers of Greece: An Edition and Translation of the "
           "Remaining Fragments of the Pre-Sokratic Philosophers, London: Kegan Paul, Trench, "
           "Trübner & Co., 1898")
SHORT = "Fairbanks 1898"
GUTENBERG = "https://www.gutenberg.org/ebooks/78670"

FAIRBANKS_RIGHTS = {
    "status": "public_domain",
    "statement": (
        "Arthur Fairbanks (1864–1944). Published 1898, before 1931: public domain in the US. "
        "Author died 1944: life + 70 expired in the EU and UK. Text taken from the Project "
        "Gutenberg transcription (eBook #78670); only the public-domain text is used, not the "
        "Project Gutenberg trademark or licence wrapper."
    ),
    "licence": None,
}
GREEK_RIGHTS = {
    "status": "public_domain",
    "statement": (
        "Ancient text as edited by Arthur Fairbanks (1898), who states that his Greek text of "
        "Herakleitos is based on Bywater's edition (Oxford, 1877) with minor departures noted "
        "in his critical notes. " + FAIRBANKS_RIGHTS["statement"]
    ),
    "licence": None,
}


def components(number):
    """'74-76' -> ['74', '75', '76']; '130a' -> ['130a']."""
    m = re.fullmatch(r"(\d+)-(\d+)", number)
    return [str(i) for i in range(int(m.group(1)), int(m.group(2)) + 1)] if m else [number]


def scan_url(snapshot, page):
    return snapshot["source"]["scan_url_template"].format(page=page)


def page_label(pages):
    return "p. " + pages[0] if len(pages) == 1 else "pp. " + "–".join(pages)


def existing_records():
    for path in sorted(glob.glob(os.path.join(CORPUS_DIR, "her-*.json"))):
        with open(path, encoding="utf-8") as f:
            yield path, json.load(f)


def next_id():
    nums = [int(m.group(1)) for p, _ in existing_records()
            if (m := re.search(r"her-(\d{4})\.json$", p))]
    return "her-%04d" % (max(nums, default=0) + 1)


def already_has(fairbanks_number):
    for path, rec in existing_records():
        for ref in rec.get("references", {}).get("other", []):
            if ref.get("system", "").startswith(SHORT) and ref.get("ref") == fairbanks_number:
                return path
    return None


def build(snapshot, frag, record_id, dk, today):
    n = frag["fairbanks_number"]
    g, t = frag["greek"], frag["translation"]

    other = [{"system": SHORT, "ref": n}]
    if re.fullmatch(r"\d+(-\d+)?", n):
        # Fairbanks 1898, p. 32, n. [30]: "I keep Bywater's numbers, though I omit some of his fragments."
        other.append({"system": "Bywater 1877 (numbering kept by Fairbanks 1898, p. 32 n.)", "ref": n})

    # For a combined entry such as 41-42, Fairbanks files the notes under 41 and 42.
    by_number = {x["fairbanks_number"]: x for x in snapshot["fragments"]}
    note_sources = [frag] + [by_number[c] for c in components(n) if c != n and c in by_number]
    notes = []
    for src in note_sources:
        where = f"{SHORT}, Sources and Critical Notes, fr. {src['fairbanks_number']}"
        if src.get("sources_note"):
            notes.append({"kind": "attribution", "text": src["sources_note"], "source": where})
        for cn in src.get("critical_notes", []):
            notes.append({"kind": "variant", "text": cn, "source": where})
    if frag.get("spurious"):
        notes.append({"kind": "uncertainty", "text": "Fairbanks prints this among the 'Spurious Fragments'.",
                      "source": f"{SHORT}, {page_label(g['pages'])}"})

    checks = [
        f"compare the Greek letter by letter with the scan ({', '.join(scan_url(snapshot, p) for p in g['pages'])}), "
        "including accents, breathings and punctuation",
        f"compare the translation with the scan ({', '.join(scan_url(snapshot, p) for p in t['pages'])})",
        "check the notes against the 'Sources and Critical Notes' in the scan",
    ]
    if dk is None:
        checks.append("add the DK reference from a source you have read, or leave it null")
    checks += [f"transcription flag: {fl}" for fl in frag.get("transcription_flags", [])]
    checks.append("a second person checks all of the above")

    return {
        "schema_version": 1,
        "id": record_id,
        "author": "Heraclitus",
        "references": {"dk": dk, "kahn": None, "other": other},
        "greek": {
            "text": g["text"],
            "source": {
                "edition": EDITION,
                "page_or_section": f"{page_label(g['pages'])}, fr. {n}",
                "url": scan_url(snapshot, g["pages"][0]),
            },
            "rights": GREEK_RIGHTS,
        },
        "translations": [{
            "lang": "en",
            "text": t["text"],
            "translator": "Arthur Fairbanks",
            "publication": f"The First Philosophers of Greece, London, 1898, {page_label(t['pages'])}",
            "year": 1898,
            "source_url": scan_url(snapshot, t["pages"][0]),
            "rights": FAIRBANKS_RIGHTS,
            "is_paraphrase": False,
        }],
        "textual_notes": notes,
        "review": {
            "status": "draft",
            "reviewed_by": None,
            "reviewed_on": None,
            "notes": "To do before verification: " + "; ".join(f"({i}) {c}" for i, c in enumerate(checks, 1)) + ".",
        },
        "history": [{
            "date": today,
            "change": (f"Draft generated by tools/corpus/new_fragment.py from {SHORT} fr. {n}, "
                       f"via the Project Gutenberg transcription ({GUTENBERG}, "
                       f"sha256 {snapshot['source']['file_sha256'][:12]}…)."),
        }],
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fairbanks", required=True, help="Fairbanks (= Bywater) fragment number, e.g. 1, 41-42, 130a")
    ap.add_argument("--dk", help='Diels–Kranz reference you have read in a source, e.g. "22 B 50"')
    ap.add_argument("--id", help="record id (default: next free her-NNNN)")
    ap.add_argument("--print", action="store_true", help="print the record instead of writing it")
    ap.add_argument("--force", action="store_true", help="scaffold even if the snapshot flags this fragment")
    args = ap.parse_args(argv)

    with open(SNAPSHOT, encoding="utf-8") as f:
        snapshot = json.load(f)
    frag = next((x for x in snapshot["fragments"] if x["fairbanks_number"] == args.fairbanks), None)
    if frag is None:
        sys.exit(f"No Fairbanks fragment {args.fairbanks!r} in {SNAPSHOT}")
    if "same_as" in frag:
        sys.exit(f"Fairbanks {args.fairbanks} is printed as identical with {frag['same_as']}; use that number.")
    if "greek" not in frag or "translation" not in frag:
        related = sorted(x["fairbanks_number"] for x in snapshot["fragments"]
                         if x is not frag and set(components(x["fairbanks_number"])) & set(components(args.fairbanks)))
        sys.exit(f"Fairbanks {args.fairbanks} has no "
                 f"{'Greek' if 'greek' not in frag else 'translation'} of its own in the snapshot. "
                 + (f"Fairbanks prints it in a combined entry; the related entries are {', '.join(related)}. "
                    "Their Greek, translation and notes do not line up one-to-one, so assemble this record by hand."
                    if related else f"His note: {frag.get('sources_note') or '—'}"))
    if frag.get("transcription_flags") and not args.force:
        sys.exit("This fragment is flagged; check the scan first, then rerun with --force:\n  - "
                 + "\n  - ".join(frag["transcription_flags"]))
    if args.dk is not None and not re.fullmatch(r"22 [AB] \d+[a-z]?", args.dk):
        sys.exit(f"--dk {args.dk!r} does not look like a DK reference such as '22 B 50'.")

    dup = already_has(args.fairbanks)
    if dup and not args.print:
        sys.exit(f"{os.path.relpath(dup, ROOT)} already references {SHORT} {args.fairbanks}.")

    record_id = args.id or next_id()
    record = build(snapshot, frag, record_id, args.dk, datetime.date.today().isoformat())
    text = json.dumps(record, ensure_ascii=False, indent=2) + "\n"

    if args.print:
        sys.stdout.write(text)
        return
    path = os.path.join(CORPUS_DIR, record_id + ".json")
    if os.path.exists(path):
        sys.exit(f"{os.path.relpath(path, ROOT)} already exists; not overwriting.")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Wrote {os.path.relpath(path, ROOT)} (draft). Greek: {frag['greek']['text']}")


if __name__ == "__main__":
    main()
