#!/usr/bin/env python3
"""Extract the Heraclitus fragments from the Project Gutenberg HTML of
Arthur Fairbanks, *The First Philosophers of Greece* (London, 1898),
eBook #78670, transcribed by the Online Distributed Proofreading Team.

The output is a *source snapshot*: a faithful, machine-readable copy of what
the transcription says, keyed by Fairbanks's fragment number, with the printed
page on which each Greek text and translation begins. Nothing is corrected or
normalised except Unicode NFC and whitespace (line breaks are joined).

Fairbanks's own commentary paragraphs (printed after each translation) are
kept in a separate `commentary` field because they are interpretation, not
translation; corpus records must not show them by default.

Usage:
    python3 -I tools/corpus/extract_fairbanks.py <pg78670-images.html> <out.json>

Download the HTML from https://www.gutenberg.org/ebooks/78670 (or a mirror
such as https://aleph.pglaf.org/cache/epub/78670/pg78670-images.html).
"""

import hashlib
import html
import json
import re
import sys
import unicodedata
from html.parser import HTMLParser

SCAN_ID = "firstphilosopher00fair"  # Internet Archive scan; printed pages map 1:1


class Blocks(HTMLParser):
    """Flatten the document into a list of (kind, text) blocks.

    kind is one of: "page" (printed page number), "h" (heading),
    "p" (top-level paragraph), "bq" (paragraph inside a blockquote).
    A page marker inside a paragraph is emitted as an inline "{{page:N}}" token
    so we can tell when a fragment runs over a page break.
    """

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks = []
        self.buf = None
        self.kind = None
        self.bq_depth = 0
        self.in_pagenum = False
        self.pagenum_text = ""
        self.in_fnanchor = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "blockquote":
            self.bq_depth += 1
        elif tag in ("p", "h2", "h3", "h4"):
            self.buf = []
            self.kind = "h" if tag.startswith("h") else ("bq" if self.bq_depth else "p")
        elif tag == "span" and "pagenum" in (attrs.get("class") or ""):
            self.in_pagenum = True
            self.pagenum_text = ""
        elif tag == "a" and "fnanchor" in (attrs.get("class") or ""):
            # Footnote anchor such as "[30]": not part of the text; keep a token.
            self.in_fnanchor = True
            if self.buf is not None:
                self.buf.append("{{fn:%s}}" % attrs["href"].rsplit("_", 1)[-1])

    def handle_endtag(self, tag):
        if tag == "blockquote":
            self.bq_depth -= 1
        elif tag == "a" and self.in_fnanchor:
            self.in_fnanchor = False
        elif tag == "span" and self.in_pagenum:
            self.in_pagenum = False
            page = self.pagenum_text.strip("[] ")
            if self.buf is not None:
                self.buf.append("{{page:%s}}" % page)
            else:
                self.blocks.append(("page", page))
        elif tag in ("p", "h2", "h3", "h4") and self.buf is not None:
            text = clean("".join(self.buf))
            self.buf = None
            # A paragraph holding only a page marker is a page marker.
            m = re.fullmatch(r"\{\{page:([^}]+)\}\}", text)
            if m:
                self.blocks.append(("page", m.group(1)))
            elif text:
                self.blocks.append((self.kind, text))

    def handle_data(self, data):
        if self.in_fnanchor:
            return
        if self.in_pagenum:
            self.pagenum_text += data
        elif self.buf is not None:
            self.buf.append(data)


def clean(text):
    text = html.unescape(text)
    text = text.replace("\u2060", "")  # word joiners the transcribers put around page markers
    text = re.sub(r"\s+", " ", text).strip()
    return unicodedata.normalize("NFC", text)


NUM = re.compile(r"^(\d+[a-z]?(?:-\d+[a-z]?)?)\.\s*(.*)$", re.S)
XREF = re.compile(r"^\(?(\d+[a-z]?)(?: =|\. Identical with) (\d+[a-z]?)\.?\)?$")
# Note 34 is printed "34," in the transcription; accepted in notes only, and flagged.
NUM_COMMA = re.compile(r"^(\d+[a-z]?),\s+(.*)$", re.S)
LEADING_PAGE =re.compile(r"^\{\{page:([^}]+)\}\}\s*")


FOOTNOTE = re.compile(r'<div class="footnote"><p><a [^>]*id="Footnote_([^"]+)">\[[^\]]+\]</a>(.*?)</p></div>', re.S)
FN_TOKEN = re.compile(r"\s*\{\{fn:([^}]+)\}\}")
# Another fragment number inside a text, e.g. "... 54. βορβόρῳ χαίρειν."
EMBEDDED_NUMBER = re.compile(r"\d")
# "v. 19.": Fairbanks prints this number together with another fragment.
SEE_OTHER = re.compile(r"^v\. (\d+[a-z]?)\.$")


def read_footnotes(source_html):
    return {n: clean(re.sub(r"<[^>]+>", "", body)) for n, body in FOOTNOTE.findall(source_html)}


def take_footnotes(text, footnotes):
    """Remove footnote tokens; return (text, [footnote texts])."""
    found = [footnotes[n] for n in FN_TOKEN.findall(text)]
    return FN_TOKEN.sub("", text), found


def split_page_tokens(text, page):
    """Return (text without tokens, first page, last page)."""
    first = page
    pages = re.findall(r"\{\{page:([^}]+)\}\}", text)
    last = pages[-1] if pages else page
    text = re.sub(r"\s*\{\{page:[^}]+\}\}\s*", " ", text).strip()
    return text, first, last


def main(src, out):
    raw = open(src, "rb").read()
    parser = Blocks()
    parser.feed(raw.decode("utf-8"))
    footnotes = read_footnotes(raw.decode("utf-8"))
    blocks = parser.blocks

    # Locate the Heraclitus section: from "Fragments of Herakleitos." up to the
    # next (b) heading, "Passages in Plato and Aristotle ...".
    start = next(i for i, (k, t) in enumerate(blocks)
                 if k == "h" and "Fragments of Herakleitos" in t)
    end = next(i for i, (k, t) in enumerate(blocks)
               if i > start and k == "h" and t.startswith("Passages in Plato"))

    # The page marker immediately before the heading is the first Greek page.
    page = next(t for k, t in reversed(blocks[:start]) if k == "page")

    frags = {}
    section = "greek"
    spurious = False
    current = None  # (number, field) the next blockquote belongs to

    for kind, text in blocks[start + 1:end]:
        if kind == "page":
            page = text
            continue
        if kind == "h":
            if "Spurious" in text:
                spurious = True
            elif "Sources and Critical Notes" in text:
                section = "notes"
            elif text.startswith("Translation"):
                section = "translation"
            current = None
            continue

        if kind == "bq":
            if current is None:
                raise SystemExit(f"Unattached blockquote in {section}: {text[:60]!r}")
            num, field = current
            body, fns = take_footnotes(text, footnotes)
            body, _, _ = split_page_tokens(body, page)
            frags[num].setdefault(field, []).append(body)
            for fn in fns:
                frags[num].setdefault("footnotes", []).append(fn)
            continue

        xref = XREF.match(text)
        if xref:
            # e.g. "56 = 45.": Fairbanks prints no separate text for this number.
            rec = frags.setdefault(xref.group(1), {"fairbanks_number": xref.group(1)})
            rec.setdefault("same_as", xref.group(2))
            current = None
            continue

        m = NUM.match(text)
        flag = None
        if not m and section == "notes":
            m = NUM_COMMA.match(text)
            if m:
                flag = "Note number printed with a comma ('%s,') in the transcription; check the scan." % m.group(1)
            elif current is not None:
                # An unnumbered paragraph continuing the previous fragment's note.
                body, _, _ = split_page_tokens(text, page)
                frags[current[0]].setdefault("critical_notes", []).append(body)
                continue
        if not m:
            raise SystemExit(f"Unnumbered paragraph in {section}: {text[:60]!r}")
        num, body = m.group(1), m.group(2)
        body, fns = take_footnotes(body, footnotes)
        # A page break right after the number: the fragment starts on the new page.
        while (lead := LEADING_PAGE.match(body)):
            page = lead.group(1)
            body = body[lead.end():]
        body, first, last = split_page_tokens(body, page)
        if last != page:
            page = last
        rec = frags.setdefault(num, {"fairbanks_number": num})
        if section in ("greek", "translation") and (see := SEE_OTHER.match(body)):
            rec["same_as"] = see.group(1)
            current = None
            continue
        if flag:
            rec.setdefault("transcription_flags", []).append(flag)
        for fn in fns:
            rec.setdefault("footnotes", []).append(fn)

        if section == "greek":
            rec["spurious"] = spurious
            rec["greek"] = {"text": body, "pages": pages(first, last)}
            if EMBEDDED_NUMBER.search(body):
                rec.setdefault("transcription_flags", []).append(
                    "Greek text contains a digit: probably another fragment's number, so the printed "
                    "paragraph may combine fragments (see the notes). Check the scan and decide by hand.")
            current = None
        elif section == "notes":
            rec["sources_note"] = body
            current = (num, "critical_notes")
        else:
            rec["translation"] = {"text": body, "pages": pages(first, last)}
            current = (num, "commentary")

    ordered = sorted(frags.values(), key=lambda r: (int(re.match(r"\d+", r["fairbanks_number"]).group()),
                                                      r["fairbanks_number"]))
    snapshot = {
        "about": (
            "Machine extraction of the Heraclitus fragments from Arthur Fairbanks, "
            "The First Philosophers of Greece (London: Kegan Paul, Trench, Trübner & Co., 1898), "
            "as transcribed by the Online Distributed Proofreading Team for Project Gutenberg (eBook #78670). "
            "Fairbanks states (Preface) that his Greek text of Herakleitos is based on Bywater's edition, "
            "differing in minor details indicated in his notes. Numbers are Fairbanks's. "
            "Only NFC normalisation and whitespace joining were applied. "
            "'commentary' is Fairbanks's interpretation and is not translation."
        ),
        "source": {
            "gutenberg_ebook": "https://www.gutenberg.org/ebooks/78670",
            "file_sha256": hashlib.sha256(raw).hexdigest(),
            "scan_url_template": f"https://archive.org/details/{SCAN_ID}/page/{{page}}/mode/1up",
        },
        "fragments": ordered,
    }
    with open(out, "w", encoding="utf-8") as f:
        json.dump(snapshot, f, ensure_ascii=False, indent=2)
        f.write("\n")

    missing = [r["fairbanks_number"] for r in ordered
               if "same_as" not in r and ("greek" not in r or "translation" not in r)]
    print(f"{len(ordered)} fragments written to {out}")
    if missing:
        print("Missing Greek or translation for:", ", ".join(missing))


def pages(first, last):
    return [first] if first == last else [first, last]


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
